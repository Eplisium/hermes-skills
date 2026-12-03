#!/usr/bin/env python3
"""
Convert TrinityCore community SQL packs between schema versions.

Usage:
    python3 convert-mega-sql.py /path/to/sql-pack/ /path/to/output/

Handles:
- Column renames (Health_mod → HealthModifier, etc.)
- Column removal (InhabitType, mindmg, maxdmg, trainer_type, etc.)
- VALUES tuple adjustment (removes values at same positions as removed columns)
- gossip_menu entry → MenuID conversion
- gossip_menu_option column renames (context-sensitive, doesn't corrupt smart_scripts)
- creature_text entry → CreatureID
- npc_trainer removal (table doesn't exist in newer TC)
- INSERT IGNORE conversion (from REPLACE INTO)
- spawndist → wander_distance
- WDBVerified → VerifiedBuild
"""
import re, os, sys, subprocess

def get_db_columns(database, table, password="change_me", host="127.0.0.1", user="trinity"):
    """Get column names from a MySQL table."""
    try:
        r = subprocess.run(
            ["mysql", f"-u{user}", f"-p'{password}'", "-h", host, database,
             "-e", f"SHOW COLUMNS FROM {table};"],
            capture_output=True, text=True
        )
        return {line.split('\t')[0].lower(): line.split('\t')[0]
                for line in r.stdout.strip().split('\n')[1:]}
    except Exception:
        return {}

def parse_items(s, start):
    """Parse comma-separated items from SQL, respecting quotes and escapes."""
    items = []
    current = ''
    in_q = False
    qc = None
    i = start
    while i < len(s):
        ch = s[i]
        if in_q:
            current += ch
            if ch == '\\' and i + 1 < len(s):
                i += 1
                current += s[i]
            elif ch == qc:
                in_q = False
        elif ch in ('"', "'"):
            in_q = True
            qc = ch
            current += ch
        elif ch == ',':
            items.append(current.strip())
            current = ''
        elif ch == ')':
            if current.strip():
                items.append(current.strip())
            return items, i
        else:
            current += ch
        i += 1
    if current.strip():
        items.append(current.strip())
    return items, i

def fix_table_inserts(content, table, schema_cols, renames):
    """Fix INSERT statements for a specific table: rename columns, remove invalid ones and their values."""
    result = ''
    i = 0

    while i < len(content):
        matched = False
        for kw in ['REPLACE INTO', 'INSERT INTO', 'INSERT IGNORE INTO']:
            end = i + len(kw)
            if content[i:end].upper() == kw.upper():
                rest = content[end:].lstrip()
                for pat in [f'`{table}`', f'`{table.lower()}`', table, table.lower()]:
                    if rest.startswith(pat):
                        paren = content.find('(', i + len(kw))
                        if paren == -1:
                            break
                        cols, cols_end = parse_items(content, paren + 1)
                        cols = [c.strip().strip('`') for c in cols]

                        new_cols = []
                        remove_pos = set()
                        for idx, c in enumerate(cols):
                            c_lower = c.lower()
                            if c_lower in renames:
                                new_cols.append(renames[c_lower])
                            elif c_lower in schema_cols:
                                new_cols.append(schema_cols[c_lower])
                            else:
                                remove_pos.add(idx)

                        vals_kw = content.upper().find('VALUES', cols_end)
                        if vals_kw == -1:
                            break

                        tuples = []
                        j = vals_kw + 6
                        while j < len(content):
                            while j < len(content) and content[j] in ' \t\n\r':
                                j += 1
                            if j >= len(content) or content[j] != '(':
                                break
                            vals, tuple_end = parse_items(content, j + 1)
                            tuples.append(vals)
                            j = tuple_end + 1
                            while j < len(content) and content[j] in ' \t\n\r,':
                                j += 1
                            if j < len(content) and content[j] == ';':
                                j += 1
                                break

                        cols_f = ', '.join(f'`{c}`' for c in new_cols)
                        stmt = f"INSERT IGNORE INTO `{table}` ({cols_f}) VALUES\n"
                        for t in tuples:
                            if remove_pos:
                                new_vals = [v for idx, v in enumerate(t) if idx not in remove_pos]
                            else:
                                new_vals = t
                            stmt += '(' + ', '.join(new_vals) + '),\n'
                        result += stmt.rstrip(',\n') + ';'
                        i = j
                        matched = True
                        break
                if matched:
                    break
        if not matched:
            result += content[i]
            i += 1
    return result

def fix_gossip_menu_option_context(content, renames):
    """Fix gossip_menu_option column names in INSERT column lists ONLY (context-sensitive)."""
    def fix_cols(m):
        cols = m.group(1)
        for old, new in renames.items():
            if old == 'id':
                cols = re.sub(r'`id`', '`OptionID`', cols)
                cols = re.sub(r'(?<![a-zA-Z_])id(?![a-zA-Z_0-9])', 'OptionID', cols)
            else:
                cols = re.sub(rf'(?<![a-zA-Z_`]){old}(?![a-zA-Z_0-9])', new, cols)
        return f'({cols})'

    content = re.sub(
        r'(?:REPLACE|INSERT)\s+(?:IGNORE\s+)?INTO\s+`?gossip_menu_option`?\s*\(([^)]+)\)',
        lambda m: f'INSERT IGNORE INTO `gossip_menu_option` ' + fix_cols(m),
        content, flags=re.IGNORECASE
    )

    # Fix in SELECT/WHERE context (only on gossip_menu_option lines)
    lines = content.split('\n')
    new_lines = []
    for line in lines:
        if 'gossip_menu_option' in line.lower():
            line = re.sub(r'(?:ORDER\s+BY\s+)id\b', 'ORDER BY OptionID', line, flags=re.IGNORECASE)
            line = re.sub(r'(?:SELECT\s+)id\b', 'SELECT OptionID', line, flags=re.IGNORECASE)
            line = re.sub(r'(?<![a-zA-Z_])menu_id(?![a-zA-Z_0-9])', 'MenuID', line)
        new_lines.append(line)
    return '\n'.join(new_lines)

def convert_file(filepath, output_path, schemas, renames):
    """Convert a single SQL file."""
    with open(filepath, 'r', errors='replace') as f:
        content = f.read().replace('\r\n', '\n').replace('\r', '\n')

    # Apply table-specific fixes
    for table, schema in schemas.items():
        table_renames = renames.get(table, {})
        content = fix_table_inserts(content, table, schema, table_renames)

    # Context-sensitive gossip_menu_option fix
    gmo_renames = renames.get('gossip_menu_option', {})
    content = fix_gossip_menu_option_context(content, gmo_renames)

    # gossip_menu: entry → MenuID
    content = re.sub(r'(gossip_menu\s+WHERE\s+)entry(?!\w)', r'\1MenuID', content, flags=re.IGNORECASE)
    content = re.sub(
        r'(?:REPLACE|INSERT)\s+(?:IGNORE\s+)?INTO\s+`?gossip_menu`?\s*\(\s*`?entry`?\s*,\s*`?text_id`?\s*\)',
        'INSERT IGNORE INTO `gossip_menu` (`MenuID`, `TextID`, `VerifiedBuild`)',
        content, flags=re.IGNORECASE
    )

    # creature table
    content = re.sub(r'(?<!\w)spawndist(?!\w)', 'wander_distance', content, flags=re.IGNORECASE)
    content = re.sub(r'REPLACE\s+INTO\s+creature\b', 'INSERT IGNORE INTO creature', content, flags=re.IGNORECASE)

    # npc_trainer removal
    content = re.sub(r'DELETE\s+FROM\s+`?npc_trainer`?.*?;', '-- SKIPPED: npc_trainer removed\n', content, flags=re.IGNORECASE)
    content = re.sub(r'INSERT\s+(?:IGNORE\s+)?INTO\s+`?npc_trainer`?[^;]+;', '-- SKIPPED: npc_trainer removed\n', content, flags=re.IGNORECASE | re.DOTALL)
    content = re.sub(r'REPLACE\s+INTO\s+`npc_trainer`[^;]+;', '-- SKIPPED: npc_trainer removed\n', content, flags=re.IGNORECASE | re.DOTALL)

    # item_template
    content = re.sub(r'(?<!\w)WDBVerified(?!\w)', 'VerifiedBuild', content, flags=re.IGNORECASE)

    # npc_text column names
    content = re.sub(r'em0_0', 'Emote0_0', content)
    content = re.sub(r'em0_1', 'Emote0_1', content)

    # creature_text context-sensitive rename
    content = re.sub(r'((?:REPLACE|INSERT).*?`?creature_text`?\s+\()entry,', r'\1CreatureID,', content, flags=re.IGNORECASE)
    content = re.sub(r'((?:REPLACE|INSERT).*?`?creature_text`?[^,]*,)groupid,', r'\1GroupID,', content, flags=re.IGNORECASE)

    # REPLACE INTO → INSERT IGNORE for remaining tables
    for tbl in ['gameobject_template', 'gameobject', 'conditions', 'npc_vendor', 'npc_text', 'game_tele']:
        content = re.sub(rf'REPLACE\s+INTO\s+`?{tbl}`?', f'INSERT IGNORE INTO `{tbl}`', content, flags=re.IGNORECASE)

    with open(output_path, 'w') as f:
        f.write(content)

def main():
    if len(sys.argv) < 3:
        print(f"Usage: {sys.argv[0]} <input_dir> <output_dir>")
        sys.exit(1)

    input_dir = sys.argv[1]
    output_dir = sys.argv[2]
    os.makedirs(output_dir, exist_ok=True)

    # Default schema mappings (override as needed)
    SCHEMAS = {
        'creature_template': get_db_columns('world', 'creature_template'),
        'creature_text': get_db_columns('world', 'creature_text'),
        'quest_template': get_db_columns('world', 'quest_template'),
        'gossip_menu_option': get_db_columns('world', 'gossip_menu_option'),
        'creature_template_addon': get_db_columns('world', 'creature_template_addon'),
        'gameobject_template': get_db_columns('world', 'gameobject_template'),
        'npc_vendor': get_db_columns('world', 'npc_vendor'),
    }

    RENAMES = {
        'creature_template': {
            'health_mod': 'HealthModifier', 'mana_mod': 'ManaModifier', 'armor_mod': 'ArmorModifier',
            'dmg_multiplier': 'DamageModifier',
        },
        'creature_text': {'entry': 'CreatureID', 'groupid': 'GroupID'},
        'quest_template': {
            'method': 'QuestType', 'rewardmoneymaxlevel': 'RewardBonusMoney',
            'rewardtitleid': 'RewardTitle', 'level': 'QuestLevel', 'title': 'LogTitle',
            'objectives': 'LogDescription', 'details': 'QuestDescription', 'endtext': 'AreaDescription',
            'rewarditemid1': 'RewardItem1', 'rewarditemid2': 'RewardItem2',
            'rewarditemid3': 'RewardItem3', 'rewarditemid4': 'RewardItem4',
            'rewarditemcount1': 'RewardAmount1', 'rewarditemcount2': 'RewardAmount2',
            'rewarditemcount3': 'RewardAmount3', 'rewarditemcount4': 'RewardAmount4',
            'rewardchoiceitemcount1': 'RewardChoiceItemQuantity1',
            'rewardchoiceitemcount2': 'RewardChoiceItemQuantity2',
            'rewardchoiceitemcount3': 'RewardChoiceItemQuantity3',
            'rewardchoiceitemcount4': 'RewardChoiceItemQuantity4',
            'rewardchoiceitemcount5': 'RewardChoiceItemQuantity5',
            'rewardchoiceitemcount6': 'RewardChoiceItemQuantity6',
        },
        'gossip_menu_option': {
            'menu_id': 'MenuID', 'option_icon': 'OptionIcon', 'option_text': 'OptionText',
            'option_id': 'OptionType', 'npc_option_npcflag': 'OptionNpcFlag',
            'action_menu_id': 'ActionMenuID', 'action_poi_id': 'ActionPoiID',
            'box_coded': 'BoxCoded', 'box_money': 'BoxMoney', 'box_text': 'BoxText',
            'id': 'OptionID',
        },
    }

    sql_files = sorted([f for f in os.listdir(input_dir) if f.endswith('.sql')],
                       key=lambda x: int(re.match(r'(\d+)', x).group(1)) if re.match(r'(\d+)', x) else 999)

    for f in sql_files:
        convert_file(os.path.join(input_dir, f), os.path.join(output_dir, f), SCHEMAS, RENAMES)
        print(f"✓ {f}")

    print(f"\nConverted {len(sql_files)} files to {output_dir}")

if __name__ == '__main__':
    main()
