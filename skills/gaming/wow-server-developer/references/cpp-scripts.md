# TrinityCore C++ Script Examples

Comprehensive C++ scripts for TrinityCore 3.3.5a. Sources: TrinityCore 3.3.5 branch (cs_misc.cpp, boss_moroes.cpp, item_scripts.cpp, spell_generic.cpp, spell_warrior.cpp, go_scripts.cpp, instance_karazhan.cpp, npc_innkeeper.cpp, ScriptMgr.h).

---

## 1. CUSTOM COMMAND SCRIPT (CommandScript with RBAC)

```cpp
#include "ScriptMgr.h"
#include "Chat.h"
#include "Player.h"
#include "Language.h"

using namespace Trinity::ChatCommands;

class custom_commandscript : public CommandScript
{
public:
    custom_commandscript() : CommandScript("custom_commandscript") { }

    ChatCommandTable GetCommands() const override
    {
        static ChatCommandTable customCommandTable =
        {
            { "hello",   HandleHelloCommand,   rbac::RBAC_PERM_COMMAND_HELP,  Console::No },
            { "buffme",  HandleBuffMeCommand,   rbac::RBAC_PERM_COMMAND_AURA,  Console::No },
            { "info",    HandleInfoCommand,     rbac::RBAC_PERM_COMMAND_HELP,  Console::Yes },
        };

        static ChatCommandTable commandTable =
        {
            { "custom", customCommandTable },
        };

        return commandTable;
    }

    // Handler signature: static bool Handler(ChatHandler* handler, ...)
    static bool HandleHelloCommand(ChatHandler* handler)
    {
        Player* player = handler->GetPlayer();
        handler->PSendSysMessage("Hello from custom command!");
        return true;
    }

    static bool HandleBuffMeCommand(ChatHandler* handler)
    {
        Player* player = handler->GetPlayer();
        player->CastSpell(player, 48161, true); // Power Word: Fortitude
        handler->PSendSysMessage("You have been buffed!");
        return true;
    }

    // Console-compatible handler (Console::Yes)
    static bool HandleInfoCommand(ChatHandler* handler)
    {
        handler->PSendSysMessage("Server uptime: %u seconds",
            sWorld->GetUptime());
        handler->PSendSysMessage("Online players: %u",
            sWorld->GetPlayerCount());
        return true;
    }
};

void AddSC_custom_commandscript()
{
    new custom_commandscript();
}
```

### Subcommands with Args

```cpp
// From cs_misc.cpp — subcommands under a parent
static ChatCommandTable GetCommands() const override
{
    static ChatCommandTable customCommandTable =
    {
        { "tele",   HandleTeleCommand,   rbac::RBAC_PERM_COMMAND_TELE, Console::No },
        { "heal",   HandleHealCommand,   rbac::RBAC_PERM_COMMAND_HEAL, Console::No },
    };

    static ChatCommandTable commandTable =
    {
        { "my", customCommandTable },
    };

    return commandTable;
}

// Command: .my tele <location>
static bool HandleTeleCommand(ChatHandler* handler, char const* args)
{
    if (!args || !*args)
    {
        handler->PSendSysMessage("Usage: .my tele <location>");
        return false;
    }
    std::string location(args);
    handler->PSendSysMessage("Teleporting to %s...", location.c_str());
    return true;
}

// Command: .my heal <playername> <amount>
static bool HandleHealCommand(ChatHandler* handler, Optional<PlayerIdentifier> player, uint32 amount)
{
    if (!player)
        player = PlayerIdentifier::FromTargetOrSelf(handler);
    if (!player)
        return false;

    Player* target = player->GetConnectedPlayer();
    if (!target)
    {
        handler->PSendSysMessage("Player not found or offline.");
        return false;
    }

    target->SetHealth(std::min(target->GetHealth() + amount, target->GetMaxHealth()));
    handler->PSendSysMessage("Healed %s for %u.", target->GetName().c_str(), amount);
    return true;
}
```

---

## 2. CREATURE AI SCRIPT (BossAI)

```cpp
#include "ScriptMgr.h"
#include "ScriptedCreature.h"
#include "SpellScript.h"
#include "InstanceScript.h"

enum MoroesTexts
{
    SAY_AGGRO    = 0,
    SAY_SPECIAL  = 1,
    SAY_SLAY     = 2,
    SAY_DEATH    = 3,
    EMOTE_FRENZY = 4
};

enum MoroesSpells
{
    SPELL_VANISH       = 29448,
    SPELL_GARROTE      = 37066,
    SPELL_BLIND        = 34694,
    SPELL_GOUGE        = 29425,
    SPELL_FRENZY       = 37023,
};

enum MoroesEvents
{
    EVENT_VANISH = 1,
    EVENT_GARROTE,
    EVENT_BLIND,
    EVENT_GOUGE,
    EVENT_FRENZY
};

struct boss_moroes : public BossAI
{
    boss_moroes(Creature* creature) : BossAI(creature, DATA_MOROES), _frenzied(false) { }

    void Reset() override
    {
        _Reset();
        _frenzied = false;
    }

    void JustEngagedWith(Unit* who) override
    {
        BossAI::JustEngagedWith(who);
        Talk(SAY_AGGRO);

        events.ScheduleEvent(EVENT_VANISH, 35s);
        events.ScheduleEvent(EVENT_BLIND, 35s);
        events.ScheduleEvent(EVENT_GOUGE, 23s);
    }

    void DamageTaken(Unit* /*attacker*/, uint32& damage, DamageEffectType, SpellInfo const*) override
    {
        if (!_frenzied && me->HealthBelowPctDamaged(30, damage))
        {
            _frenzied = true;
            events.ScheduleEvent(EVENT_FRENZY, 0s);
        }
    }

    void KilledUnit(Unit* /*victim*/) override { Talk(SAY_SLAY); }

    void JustDied(Unit* /*killer*/) override
    {
        _JustDied();
        Talk(SAY_DEATH);
    }

    void UpdateAI(uint32 diff) override
    {
        if (!UpdateVictim())
            return;

        events.Update(diff);

        if (me->HasUnitState(UNIT_STATE_CASTING))
            return;

        while (uint32 eventId = events.ExecuteEvent())
        {
            switch (eventId)
            {
                case EVENT_VANISH:
                    DoCastSelf(SPELL_VANISH);
                    events.ScheduleEvent(EVENT_GARROTE, 3s, 9s);
                    events.Repeat(45s, 50s);
                    break;
                case EVENT_GARROTE:
                    me->RemoveAurasDueToSpell(SPELL_VANISH);
                    if (Unit* target = SelectTarget(SelectTargetMethod::Random, 0, 10.0f, true))
                        DoCast(target, SPELL_GARROTE, true);
                    break;
                case EVENT_BLIND:
                    if (Unit* target = SelectTarget(SelectTargetMethod::Random, 0, 10.0f, true))
                        DoCast(target, SPELL_BLIND);
                    events.Repeat(40s);
                    break;
                case EVENT_GOUGE:
                    DoCastVictim(SPELL_GOUGE);
                    events.Repeat(23s);
                    break;
                case EVENT_FRENZY:
                    DoCastSelf(SPELL_FRENZY);
                    break;
                default:
                    break;
            }

            if (me->HasUnitState(UNIT_STATE_CASTING))
                return;
        }

        DoMeleeAttackIfReady();
    }

private:
    bool _frenzied;
};

// Registration
class boss_moroes_script : public CreatureScript
{
public:
    boss_moroes_script() : CreatureScript("boss_moroes") { }

    CreatureAI* GetAI(Creature* creature) const override
    {
        return GetKarazhanAI<boss_moroes>(creature);
    }
};

void AddSC_boss_moroes()
{
    new boss_moroes_script();
}
```

### Simpler ScriptedAI with TaskScheduler

```cpp
#include "TaskScheduler.h"

struct my_npc_ai : public ScriptedAI
{
    my_npc_ai(Creature* creature) : ScriptedAI(creature) { }

    void Reset() override
    {
        scheduler.CancelAll();
        scheduler.SetValidator([this] {
            return !me->HasUnitState(UNIT_STATE_CASTING);
        });
    }

    void JustEngagedWith(Unit* /*who*/) override
    {
        scheduler
            .Schedule(10s, 20s, [this](TaskContext task) {
                if (Unit* target = SelectTarget(SelectTargetMethod::Random, 0, 100, true))
                    DoCast(target, 133);  // Fireball
                task.Repeat(15s, 25s);
            })
            .Schedule(20s, 30s, [this](TaskContext task) {
                DoCastVictim(116);  // Frostbolt
                task.Repeat(20s, 30s);
            });
    }

    void UpdateAI(uint32 diff) override
    {
        if (!UpdateVictim())
            return;

        scheduler.Update(diff);
        DoMeleeAttackIfReady();
    }

private:
    TaskScheduler scheduler;
};
```

### Innkeeper Gossip NPC (Real TC Pattern)

```cpp
#include "ScriptMgr.h"
#include "ScriptedCreature.h"
#include "ScriptedGossip.h"
#include "Player.h"
#include "WorldSession.h"

class npc_innkeeper : public CreatureScript
{
public:
    npc_innkeeper() : CreatureScript("npc_innkeeper") { }

    struct npc_innkeeperAI : public ScriptedAI
    {
        npc_innkeeperAI(Creature* creature) : ScriptedAI(creature) { }

        bool OnGossipHello(Player* player) override
        {
            InitGossipMenuFor(player, 9733);

            if (me->IsQuestGiver())
                player->PrepareQuestMenu(me->GetGUID());

            if (me->IsVendor())
                AddGossipItemFor(player, 9733, 2, GOSSIP_SENDER_MAIN, GOSSIP_ACTION_TRADE);

            if (me->IsInnkeeper())
                AddGossipItemFor(player, 9733, 1, GOSSIP_SENDER_MAIN, GOSSIP_ACTION_INN);

            player->TalkedToCreature(me->GetEntry(), me->GetGUID());
            SendGossipMenuFor(player, player->GetGossipTextId(me), me->GetGUID());
            return true;
        }

        bool OnGossipSelect(Player* player, uint32 /*menuId*/, uint32 gossipListId) override
        {
            uint32 const action = player->PlayerTalkClass->GetGossipOptionAction(gossipListId);
            ClearGossipMenuFor(player);
            CloseGossipMenuFor(player);

            switch (action)
            {
                case GOSSIP_ACTION_TRADE:
                    player->GetSession()->SendListInventory(me->GetGUID());
                    break;
                case GOSSIP_ACTION_INN:
                    player->SetBindPoint(me->GetGUID());
                    break;
            }
            return true;
        }
    };

    CreatureAI* GetAI(Creature* creature) const override
    {
        return new npc_innkeeperAI(creature);
    }
};

void AddSC_npc_innkeeper()
{
    new npc_innkeeper();
}
```

---

## 3. WORLD SCRIPT (WorldScript hooks)

```cpp
#include "ScriptMgr.h"
#include "World.h"

class custom_worldscript : public WorldScript
{
public:
    custom_worldscript() : WorldScript("custom_worldscript") { }

    void OnOpenStateChange(bool open) override
    {
        if (open)
            LOG_INFO("server.loading", "World is now open!");
    }

    void OnConfigLoad(bool reload) override
    {
        if (reload)
            LOG_INFO("server.loading", "Config reloaded!");
    }

    void OnMotdChange(std::string& newMotd) override
    {
        // Can modify MOTD before it's set
    }

    void OnShutdownInitiate(ShutdownExitCode code, ShutdownMask mask) override
    {
        LOG_INFO("server.loading", "Shutdown initiated!");
    }

    void OnShutdownCancel() override { }

    void OnUpdate(uint32 diff) override
    {
        // Called every world tick — DON'T do heavy work here!
    }

    void OnStartup() override
    {
        LOG_INFO("server.loading", "World has started!");
    }

    void OnShutdown() override
    {
        LOG_INFO("server.loading", "World is shutting down!");
    }
};

void AddSC_custom_worldscript()
{
    new custom_worldscript();
}
```

### FormulaScript (XP/Honor Modification)

```cpp
class custom_formulascript : public FormulaScript
{
public:
    custom_formulascript() : FormulaScript("custom_formulascript") { }

    void OnHonorCalculation(float& honor, uint8 level, float multiplier) override
    {
        honor *= 2.0f; // Double honor
    }

    void OnBaseGainCalculation(uint32& gain, uint8 playerLevel, uint8 mobLevel,
        ContentLevels content) override
    {
        gain = uint32(gain * 1.5f); // 50% more XP
    }

    void OnGainCalculation(uint32& gain, Player* player, Unit* unit) override
    {
        // Modify XP gain per-player
    }
};
```

---

## 4. PLAYER SCRIPT (All Hooks)

```cpp
#include "ScriptMgr.h"
#include "Player.h"
#include "Chat.h"

class custom_playerscript : public PlayerScript
{
public:
    custom_playerscript() : PlayerScript("custom_playerscript") { }

    // PvP kill
    void OnPVPKill(Player* killer, Player* killed) override { }

    // PvE kill
    void OnCreatureKill(Player* killer, Creature* killed) override { }

    // Player killed by creature
    void OnPlayerKilledByCreature(Creature* killer, Player* killed) override { }

    // Level change (after applied)
    void OnLevelChanged(Player* player, uint8 oldLevel) override
    {
        if (player->GetLevel() == 80)
        {
            ChatHandler(player->GetSession()).PSendSysMessage(
                "Congratulations on reaching level 80!");
        }
    }

    // Money changed (before modification, can modify amount)
    void OnMoneyChanged(Player* player, int32& amount) override { }

    // XP gain (before given, can modify amount)
    void OnGiveXP(Player* player, uint32& amount, Unit* victim) override
    {
        amount = uint32(amount * 2.0f); // Double XP
    }

    // Reputation change (before applied)
    void OnReputationChange(Player* player, uint32 factionId,
        int32& standing, bool incremental) override { }

    // Duel events
    void OnDuelRequest(Player* target, Player* challenger) override { }
    void OnDuelStart(Player* player1, Player* player2) override { }
    void OnDuelEnd(Player* winner, Player* loser, DuelCompleteType type) override { }

    // Chat hooks (all overloads)
    void OnChat(Player* player, uint32 type, uint32 lang, std::string& msg) override { }
    void OnChat(Player* player, uint32 type, uint32 lang, std::string& msg, Player* receiver) override { }
    void OnChat(Player* player, uint32 type, uint32 lang, std::string& msg, Group* group) override { }
    void OnChat(Player* player, uint32 type, uint32 lang, std::string& msg, Guild* guild) override { }
    void OnChat(Player* player, uint32 type, uint32 lang, std::string& msg, Channel* channel) override { }

    // Emotes
    void OnEmote(Player* player, Emote emote) override { }
    void OnTextEmote(Player* player, uint32 textEmote, uint32 emoteNum, ObjectGuid guid) override { }

    // Spell cast
    void OnSpellCast(Player* player, Spell* spell, bool skipCheck) override { }

    // Login/Logout
    void OnLogin(Player* player, bool firstLogin) override
    {
        if (firstLogin)
            ChatHandler(player->GetSession()).PSendSysMessage("Welcome to the server!");
    }

    void OnLogout(Player* player) override { }

    // Character creation/deletion
    void OnCreate(Player* player) override { }
    void OnDelete(ObjectGuid guid, uint32 accountId) override { }

    // Save
    void OnSave(Player* player) override { }

    // Instance binding
    void OnBindToInstance(Player* player, Difficulty difficulty,
        uint32 mapId, bool permanent, uint8 extendState) override { }

    // Zone/Map change
    void OnUpdateZone(Player* player, uint32 newZone, uint32 newArea) override { }
    void OnMapChanged(Player* player) override { }

    // Quest events
    void OnQuestObjectiveProgress(Player* player, Quest const* quest,
        uint32 objectiveIndex, uint16 progress) override { }
    void OnQuestStatusChange(Player* player, uint32 questId) override { }

    // Death repop
    void OnPlayerRepop(Player* player) override { }

    // Movie complete
    void OnMovieComplete(Player* player, uint32 movieId) override { }

    // Talent reset
    void OnTalentsReset(Player* player, bool involuntarily) override { }
};

void AddSC_custom_playerscript()
{
    new custom_playerscript();
}
```

### Other Script Types (GuildScript, AccountScript, UnitScript)

```cpp
// GuildScript
class custom_guildscript : public GuildScript
{
public:
    custom_guildscript() : GuildScript("custom_guildscript") { }
    void OnAddMember(Guild* guild, Player* player, uint8& plRank) override { }
    void OnRemoveMember(Guild* guild, Player* player, bool isDisbanding, bool isKicked) override { }
    void OnCreate(Guild* guild, Player* leader, std::string const& name) override { }
    void OnDisband(Guild* guild) override { }
    void OnMemberWitdrawMoney(Guild* guild, Player* player, uint32& amount, bool isRepair) override { }
    void OnMemberDepositMoney(Guild* guild, Player* player, uint32& amount) override { }
};

// AccountScript
class custom_accountscript : public AccountScript
{
public:
    custom_accountscript() : AccountScript("custom_accountscript") { }
    void OnAccountLogin(uint32 accountId) override { }
    void OnFailedAccountLogin(uint32 accountId) override { }
};

// UnitScript (global damage/heal modification)
class custom_unitscript : public UnitScript
{
public:
    custom_unitscript() : UnitScript("custom_unitscript") { }
    void OnHeal(Unit* healer, Unit* reciever, uint32& gain) override { }
    void OnDamage(Unit* attacker, Unit* victim, uint32& damage) override { }
    void ModifyPeriodicDamageAurasTick(Unit* target, Unit* attacker, uint32& damage) override { }
    void ModifyMeleeDamage(Unit* target, Unit* attacker, uint32& damage) override { }
    void ModifySpellDamageTaken(Unit* target, Unit* attacker, int32& damage) override { }
};
```

---

## 5. ITEM SCRIPT (ItemScript)

```cpp
#include "ScriptMgr.h"
#include "Item.h"
#include "Player.h"

class item_my_custom_item : public ItemScript
{
public:
    item_my_custom_item() : ItemScript("item_my_custom_item") { }

    // Called when player uses the item
    bool OnUse(Player* player, Item* item, SpellCastTargets const& /*targets*/) override
    {
        // Only allow use in a specific zone
        if (player->GetZoneId() != 495)
        {
            player->SendEquipError(EQUIP_ERR_NONE, item, nullptr);
            return true; // Block use
        }

        return false; // Allow normal spell cast from item
    }

    // Called when item expires (timed items)
    bool OnExpire(Player* player, ItemTemplate const* /*pItemProto*/) override
    {
        // Give player a replacement item
        ItemPosCountVec dest;
        uint8 msg = player->CanStoreNewItem(NULL_BAG, NULL_SLOT, dest, 39883, 1);
        if (msg == EQUIP_ERR_OK)
            player->StoreNewItem(dest, 39883, true, GenerateItemRandomPropertyId(39883));
        return true;
    }

    // Called when item is destroyed
    bool OnRemove(Player* player, Item* item) override { return false; }

    // Called when accepting a quest from the item
    bool OnQuestAccept(Player* player, Item* item, Quest const* quest) override { return false; }

    // Called before casting combat spell from item (chance on hit)
    bool OnCastItemCombatSpell(Player* /*player*/, Unit* victim,
        SpellInfo const* /*spellInfo*/, Item* /*item*/) override
    {
        if (victim->GetLevel() > 60)
        {
            float failureChance = (victim->GetLevel() - 60) * 9.93f;
            return !roll_chance_f(failureChance);
        }
        return true;
    }
};

void AddSC_item_my_custom_item()
{
    new item_my_custom_item();
}
```

---

## 6. SPELL SCRIPT (SpellScript, AuraScript)

### SpellScript — Modify Spell Behavior

```cpp
#include "ScriptMgr.h"
#include "SpellScript.h"
#include "SpellAuraEffects.h"

enum MySpells
{
    SPELL_MY_DAMAGE     = 23881,
    SPELL_MY_HEAL       = 23885,
    SPELL_MY_TRIGGER    = 12976,
};

class spell_my_custom_damage : public SpellScript
{
    PrepareSpellScript(spell_my_custom_damage);

    bool Validate(SpellInfo const* /*spellInfo*/) override
    {
        return ValidateSpellInfo({ SPELL_MY_TRIGGER });
    }

    void HandleDamage(SpellEffIndex /*effIndex*/)
    {
        uint32 APbonus = GetCaster()->GetTotalAttackPowerValue(BASE_ATTACK);
        if (Unit* victim = GetHitUnit())
            APbonus += victim->GetTotalAuraModifier(SPELL_AURA_MELEE_ATTACK_POWER_ATTACKER_BONUS);
        SetEffectValue(CalculatePct(APbonus, GetEffectValue()));
    }

    void HandleDummy(SpellEffIndex /*effIndex*/)
    {
        GetCaster()->CastSpell(GetCaster(), SPELL_MY_TRIGGER, true);
    }

    void Register() override
    {
        OnEffectLaunchTarget += SpellEffectFn(spell_my_custom_damage::HandleDamage,
            EFFECT_0, SPELL_EFFECT_SCHOOL_DAMAGE);
        OnEffectHit += SpellEffectFn(spell_my_custom_damage::HandleDummy,
            EFFECT_1, SPELL_EFFECT_DUMMY);
    }
};
```

### SpellScript — CheckCast

```cpp
class spell_my_check_cast : public SpellScript
{
    PrepareSpellScript(spell_my_check_cast);

    SpellCastResult CheckRequirement()
    {
        if (!GetCastItem())
            return SPELL_FAILED_CANT_DO_THAT_RIGHT_NOW;
        return SPELL_CAST_OK;
    }

    void Register() override
    {
        OnCheckCast += SpellCheckCastFn(spell_my_check_cast::CheckRequirement);
    }
};
```

### SpellScript — Destination Modification

```cpp
class spell_my_dest_modify : public SpellScript
{
    PrepareSpellScript(spell_my_dest_modify);

    void SetDest(SpellDestination& dest)
    {
        Unit* caster = GetCaster();
        Position summonPos = caster->GetPosition();
        summonPos.m_positionZ += 5.0f;
        dest.Relocate(summonPos);
    }

    void Register() override
    {
        OnDestinationTargetSelect += SpellDestinationTargetSelectFn(
            spell_my_dest_modify::SetDest, EFFECT_0, TARGET_DEST_CASTER);
    }
};
```

### AuraScript — Absorb with Limit

```cpp
class spell_gen_absorb0_hitlimit1 : public AuraScript
{
    PrepareAuraScript(spell_gen_absorb0_hitlimit1);

    uint32 limit = 0;

    bool Load() override
    {
        limit = GetEffectInfo(EFFECT_1).CalcValue();
        return true;
    }

    void Absorb(AuraEffect* /*aurEff*/, DamageInfo& /*dmgInfo*/, uint32& absorbAmount)
    {
        absorbAmount = std::min(limit, absorbAmount);
    }

    void Register() override
    {
        OnEffectAbsorb += AuraEffectAbsorbFn(
            spell_gen_absorb0_hitlimit1::Absorb, EFFECT_0);
    }
};
```

### AuraScript — Proc-Based Aura

```cpp
class spell_gen_adaptive_warding : public AuraScript
{
    PrepareAuraScript(spell_gen_adaptive_warding);

    bool Validate(SpellInfo const* /*spellInfo*/) override
    {
        return ValidateSpellInfo({ 28765, 28768, 28766, 28769, 28770 });
    }

    bool CheckProc(ProcEventInfo& eventInfo)
    {
        DamageInfo* damageInfo = eventInfo.GetDamageInfo();
        if (!damageInfo || !damageInfo->GetSpellInfo())
            return false;

        switch (GetFirstSchoolInMask(eventInfo.GetSchoolMask()))
        {
            case SPELL_SCHOOL_NORMAL:
            case SPELL_SCHOOL_HOLY:
                return false;
            default:
                break;
        }
        return true;
    }

    void HandleProc(AuraEffect const* aurEff, ProcEventInfo& eventInfo)
    {
        PreventDefaultAction();
        uint32 spellId = 0;
        switch (GetFirstSchoolInMask(eventInfo.GetSchoolMask()))
        {
            case SPELL_SCHOOL_FIRE:    spellId = 28765; break;
            case SPELL_SCHOOL_NATURE:  spellId = 28768; break;
            case SPELL_SCHOOL_FROST:   spellId = 28766; break;
            case SPELL_SCHOOL_SHADOW:  spellId = 28769; break;
            case SPELL_SCHOOL_ARCANE:  spellId = 28770; break;
            default: return;
        }
        GetTarget()->CastSpell(GetTarget(), spellId, aurEff);
    }

    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(spell_gen_adaptive_warding::CheckProc);
        OnEffectProc += AuraEffectProcFn(spell_gen_adaptive_warding::HandleProc,
            EFFECT_0, SPELL_AURA_DUMMY);
    }
};
```

### AuraScript — Apply/Remove Hooks

```cpp
class spell_gen_my_aura : public AuraScript
{
    PrepareAuraScript(spell_gen_my_aura);

    void OnApply(AuraEffect const* /*aurEff*/, AuraEffectHandleModes /*mode*/)
    {
        // Do something when aura is applied
    }

    void OnRemove(AuraEffect const* /*aurEff*/, AuraEffectHandleModes /*mode*/)
    {
        if (Unit* owner = GetUnitOwner())
            owner->CastSpell(owner, 63471, true);  // Remove effect on expire
    }

    void Register() override
    {
        AfterEffectApply += AuraEffectApplyFn(spell_gen_my_aura::OnApply,
            EFFECT_0, SPELL_AURA_PERIODIC_TRIGGER_SPELL, AURA_EFFECT_HANDLE_REAL);
        AfterEffectRemove += AuraEffectRemoveFn(spell_gen_my_aura::OnRemove,
            EFFECT_0, SPELL_AURA_PERIODIC_TRIGGER_SPELL, AURA_EFFECT_HANDLE_REAL);
    }
};
```

---

## 7. GAME OBJECT SCRIPT (GameObjectScript)

```cpp
#include "ScriptMgr.h"
#include "GameObject.h"
#include "GameObjectAI.h"
#include "Player.h"

enum GildedBrazier
{
    NPC_STILLBLADE        = 17716,
    QUEST_THE_FIRST_TRIAL = 9678
};

class go_gilded_brazier : public GameObjectScript
{
public:
    go_gilded_brazier() : GameObjectScript("go_gilded_brazier") { }

    struct go_gilded_brazierAI : public GameObjectAI
    {
        go_gilded_brazierAI(GameObject* go) : GameObjectAI(go) { }

        bool OnGossipHello(Player* player) override
        {
            if (me->GetGoType() == GAMEOBJECT_TYPE_GOOBER)
            {
                if (player->GetQuestStatus(QUEST_THE_FIRST_TRIAL) == QUEST_STATUS_INCOMPLETE)
                {
                    if (Creature* Stillblade = player->SummonCreature(NPC_STILLBLADE,
                        8106.11f, -7542.06f, 151.775f, 3.02598f,
                        TEMPSUMMON_DEAD_DESPAWN, 1min))
                    {
                        Stillblade->AI()->AttackStart(player);
                    }
                }
            }
            return true;
        }
    };

    GameObjectAI* GetAI(GameObject* go) const override
    {
        return new go_gilded_brazierAI(go);
    }
};

// Prison-style random spawn
class go_ethereum_prison : public GameObjectScript
{
public:
    go_ethereum_prison() : GameObjectScript("go_ethereum_prison") { }

    struct go_ethereum_prisonAI : public GameObjectAI
    {
        go_ethereum_prisonAI(GameObject* go) : GameObjectAI(go) { }

        bool OnGossipHello(Player* player) override
        {
            me->UseDoorOrButton();

            static uint32 const NpcEntries[] = { 22810, 22811, 22812, 20783, 20784, 20785 };
            uint32 entry = NpcEntries[urand(0, 5)];

            if (Creature* creature = player->SummonCreature(entry,
                me->GetPositionX(), me->GetPositionY(), me->GetPositionZ(),
                me->GetAbsoluteAngle(player),
                TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT, 30s))
            {
                if (!creature->IsHostileTo(player))
                    creature->CastSpell(player, 39456, false);
            }
            return false;
        }
    };

    GameObjectAI* GetAI(GameObject* go) const override
    {
        return new go_ethereum_prisonAI(go);
    }
};

void AddSC_go_scripts()
{
    new go_gilded_brazier();
    new go_ethereum_prison();
}
```

---

## 8. INSTANCE SCRIPT (InstanceScript)

```cpp
#include "ScriptMgr.h"
#include "Creature.h"
#include "GameObject.h"
#include "InstanceScript.h"
#include "Map.h"

enum DataTypes
{
    DATA_MOROES      = 0,
    DATA_NIGHTBANE   = 1,
    EncounterCount   = 2,
};

enum CreatureIds
{
    NPC_MOROES       = 15687,
    NPC_NIGHTBANE    = 17225,
};

enum GameObjectIds
{
    GO_STAGE_DOOR    = 184279,
};

class instance_my_dungeon : public InstanceMapScript
{
public:
    instance_my_dungeon() : InstanceMapScript("instance_my_dungeon", 532) { }

    InstanceScript* GetInstanceScript(InstanceMap* map) const override
    {
        return new instance_my_dungeon_InstanceMapScript(map);
    }

    struct instance_my_dungeon_InstanceMapScript : public InstanceScript
    {
        instance_my_dungeon_InstanceMapScript(InstanceMap* map) : InstanceScript(map)
        {
            SetHeaders(DataHeader);
            SetBossNumber(EncounterCount);
        }

        void OnCreatureCreate(Creature* creature) override
        {
            switch (creature->GetEntry())
            {
                case NPC_MOROES:
                    MoroesGUID = creature->GetGUID();
                    break;
                case NPC_NIGHTBANE:
                    NightbaneGUID = creature->GetGUID();
                    break;
            }
        }

        void OnGameObjectCreate(GameObject* go) override
        {
            switch (go->GetEntry())
            {
                case GO_STAGE_DOOR:
                    StageDoorGUID = go->GetGUID();
                    if (GetBossState(DATA_MOROES) == DONE)
                        go->SetGoState(GO_STATE_ACTIVE);
                    break;
            }
        }

        bool SetBossState(uint32 type, EncounterState state) override
        {
            if (!InstanceScript::SetBossState(type, state))
                return false;

            switch (type)
            {
                case DATA_MOROES:
                    if (state == DONE)
                    {
                        if (GameObject* go = GetGameObject(StageDoorGUID))
                            go->SetGoState(GO_STATE_ACTIVE);
                    }
                    break;
            }
            return true;
        }

        std::string GetSaveData() override
        {
            std::ostringstream saveStream;
            saveStream << "M Y " << GetBossSaveData();
            return saveStream.str();
        }

        void Load(char const* data) override
        {
            if (!data)
            {
                OUT_LOAD_INST_DATA_FAIL;
                return;
            }

            OUT_LOAD_INST_DATA(data);

            std::istringstream loadStream(data);
            char dataHead1, dataHead2;
            loadStream >> dataHead1 >> dataHead2;

            if (dataHead1 == 'M' && dataHead2 == 'Y')
            {
                for (uint32 i = 0; i < EncounterCount; ++i)
                {
                    uint32 tmpState;
                    loadStream >> tmpState;
                    if (tmpState == IN_PROGRESS || tmpState > SPECIAL)
                        tmpState = NOT_STARTED;
                    SetBossState(i, EncounterState(tmpState));
                }
            }

            OUT_LOAD_INST_DATA_COMPLETE;
        }

    private:
        ObjectGuid MoroesGUID;
        ObjectGuid NightbaneGUID;
        ObjectGuid StageDoorGUID;
    };
};

void AddSC_instance_my_dungeon()
{
    new instance_my_dungeon();
}
```

---

## 9. DATABASE QUERY PATTERNS FROM C++

```cpp
#include "DatabaseEnv.h"
#include "Log.h"

// Three database connections:
// CharacterDatabase  - characters, guilds, etc.
// WorldDatabase      - creature_template, item_template, etc.
// LoginDatabase      - accounts, bans, etc.

// ========== SYNCHRONOUS QUERY (blocks until result) ==========
LoginDatabasePreparedStatement* stmt = LoginDatabase.GetPreparedStatement(
    LOGIN_GET_ACCOUNT_ID_BY_USERNAME);
stmt->setString(0, username);
PreparedQueryResult result = LoginDatabase.Query(stmt);

if (result)
{
    Field* fields = result->Fetch();
    uint32 accountId = fields[0].GetUInt32();
    while (result->NextRow()) { /* iterate */ }
}

// ========== ASYNCHRONOUS QUERY (non-blocking) ==========
CharacterDatabasePreparedStatement* stmt = CharacterDatabase.GetPreparedStatement(
    CHAR_SEL_CHARS_BY_ACCOUNT_ID);
stmt->setUInt32(0, accountId);
CharacterDatabase.AsyncQuery(stmt);

// ========== DIRECT EXECUTE (no result needed, synchronous) ==========
CharacterDatabasePreparedStatement* stmt = CharacterDatabase.GetPreparedStatement(
    CHAR_DEL_TUTORIALS);
stmt->setUInt32(0, accountId);
CharacterDatabase.Execute(stmt);

// ========== TRANSACTIONS (multiple queries atomically) ==========
LoginDatabaseTransaction trans = LoginDatabase.BeginTransaction();

LoginDatabasePreparedStatement* stmt1 = LoginDatabase.GetPreparedStatement(LOGIN_DEL_ACCOUNT);
stmt1->setUInt32(0, accountId);
trans->Append(stmt1);

LoginDatabasePreparedStatement* stmt2 = LoginDatabase.GetPreparedStatement(LOGIN_DEL_ACCOUNT_ACCESS);
stmt2->setUInt32(0, accountId);
trans->Append(stmt2);

LoginDatabase.CommitTransaction(trans);

// ========== RAW QUERY (synchronous, string-based) ==========
QueryResult result = WorldDatabase.Query(
    "SELECT entry, name FROM creature_template WHERE entry = {}", creatureEntry);
if (result)
{
    do
    {
        Field* fields = result->Fetch();
        uint32 entry = fields[0].GetUInt32();
        std::string name = fields[1].GetString();
    } while (result->NextRow());
}

// ========== PreparedStatement Parameter Types ==========
// stmt->setUInt8(index, value)
// stmt->setUInt16(index, value)
// stmt->setUInt32(index, value)
// stmt->setUInt64(index, value)
// stmt->setInt8/16/32/64(index, value)
// stmt->setFloat(index, value)
// stmt->setDouble(index, value)
// stmt->setString(index, value)
// stmt->setBinary(index, value)  // for BLOB fields

// ========== Field Reading Methods ==========
// fields[index].GetUInt8/16/32/64()
// fields[index].GetInt8/16/32/64()
// fields[index].GetFloat()
// fields[index].GetDouble()
// fields[index].GetString()
// fields[index].GetBinary()
// fields[index].IsNull()
```

---

## 10. BUILDING & REGISTERING CUSTOM SCRIPTS

### File Structure

```
src/server/scripts/Custom/
├── custom_script_loader.cpp      ← Registration point
├── custom_commandscript.cpp
├── custom_playerscript.cpp
├── custom_worldscript.cpp
├── boss_myboss.cpp
├── go_myobjects.cpp
├── item_myitems.cpp
├── spell_myspells.cpp
├── instance_mydungeon.cpp
└── npc_mynpcs.cpp
```

### custom_script_loader.cpp

```cpp
// Declare all custom script loading functions
void AddSC_custom_commandscript();
void AddSC_custom_playerscript();
void AddSC_custom_worldscript();
void AddSC_boss_myboss();
void AddSC_go_myobjects();
void AddSC_item_myitems();
void AddSC_spell_myspells();
void AddSC_instance_mydungeon();
void AddSC_npc_mynpcs();

// This function name must match: void Add${NameOfDirectory}Scripts()
void AddCustomScripts()
{
    AddSC_custom_commandscript();
    AddSC_custom_playerscript();
    AddSC_custom_worldscript();
    AddSC_boss_myboss();
    AddSC_go_myobjects();
    AddSC_item_myitems();
    AddSC_spell_myspells();
    AddSC_instance_mydungeon();
    AddSC_npc_mynpcs();
}
```

### SQL Linking (Bind Script to Entity)

```sql
-- Creature script
UPDATE `creature_template` SET `ScriptName`='boss_myboss' WHERE `entry`=15687;

-- GameObject script
UPDATE `gameobject_template` SET `ScriptName`='go_gilded_brazier' WHERE `entry`=181956;

-- Item script
UPDATE `item_template` SET `ScriptName`='item_my_custom_item' WHERE `entry`=12345;

-- Instance script
UPDATE `instance_template` SET `ScriptName`='instance_my_dungeon' WHERE `map`=532;

-- AreaTrigger script
UPDATE `areatrigger_scripts` SET `ScriptName`='my_areatrigger' WHERE `entry`=1234;

-- Command/Player/World scripts register automatically — no DB link needed.
```

### Build Commands

```bash
cd $SERVER_DIR/build

# Re-run cmake when adding new .cpp files
cmake $SERVER_DIR/source/tc

# Build worldserver
make worldserver -j$(nproc) 2>&1 | tail -15

# Key pitfalls:
# - Must re-run cmake <source_dir> when adding new .cpp files
# - Stop server before copying binary — "Text file busy" if running
# - Script files in Custom/ are auto-collected by CollectSourceFiles()
```

---

## 12. SOURCE PATCHES

### Free Flight Paths (ObjectMgr.cpp)

Taxi flight costs are calculated at runtime in `ObjectMgr::GetTaxiPath()`. No config or DB table controls them.

**File:** `source/tc/src/server/game/Globals/ObjectMgr.cpp`
**Function:** `ObjectMgr::GetTaxiPath(uint32 source, uint32 destination, uint32 &path, uint32 &cost)`

```cpp
// Before:
cost = dest_i->second.price;

// After:
cost = 0; // Free flight paths
```

Requires full rebuild (`make worldserver -j1`) and server restart.

| Script Type | Base Class | Registration | DB Link |
|---|---|---|---|
| Command | `CommandScript` | `AddSC_*()` | None (auto) |
| Player | `PlayerScript` | `AddSC_*()` | None (auto) |
| World | `WorldScript` | `AddSC_*()` | None (auto) |
| Formula | `FormulaScript` | `AddSC_*()` | None (auto) |
| Creature AI | `CreatureScript` + `ScriptedAI`/`BossAI` | `AddSC_*()` | `creature_template.ScriptName` |
| GameObject | `GameObjectScript` + `GameObjectAI` | `AddSC_*()` | `gameobject_template.ScriptName` |
| Item | `ItemScript` | `AddSC_*()` | `item_template.ScriptName` |
| Spell | `SpellScript` / `AuraScript` | `SpellScriptLoaderEx<>()` | `spell_script_names` table |
| Instance | `InstanceMapScript` + `InstanceScript` | `AddSC_*()` | `instance_template.ScriptName` |
| Guild | `GuildScript` | `AddSC_*()` | None (auto) |
| Account | `AccountScript` | `AddSC_*()` | None (auto) |
| Unit | `UnitScript` | `AddSC_*()` | None (auto) |
| Vehicle | `VehicleScript` | `AddSC_*()` | None (auto) |
