#!/usr/bin/env python3
"""
create_tc_account.py — Create a TrinityCore account with the correct SRP6 verifier.

TrinityCore stores the password as a verifier, not a hash. It uses RFC 5054
SRP6 with SHA-1 (NOT SHA-256 — common mistake!) and these constants:
    g = 7
    N = 0x894B645E89E1535BBDAD5B8B290650530801B18EBFBF5E8FAB3C82872A3E9BB7

Verifier formula (from src/common/Cryptography/Authentication/SRP6.cpp):
    x = SHA1( salt || SHA1( UPPER(username) || ":" || UPPER(password) ) )
    verifier = g^x mod N   (x read little-endian; verifier stored as 32-byte LITTLE-endian)

CRITICAL gotchas:
  1. SHA-1, not SHA-256. (Both are 32-byte digests, easy to mix up.)
  2. The 32-byte N above is the exact TrinityCore constant. Off-by-a-byte
     versions like 894B...08E3 are from a different project and silently
     produce verifiers that auth.log will report as "invalid password".
  3. AccountMgr::CreateAccount uppercases BOTH username and password via
     Utf8ToUpperOnlyLatin before hashing.
  4. AuthSession uppercases the USERNAME on login (so users can type any
     case for username) but does NOT uppercase the password. The SRP6 proof
     M1 from the client is computed with the raw typed password. The server
     reconstructs the expected M1 from the stored verifier; for the two to
     match, the user must type the password in the EXACT case used at
     registration. Using an all-lowercase password at registration keeps
     things simple.

Usage:
    python3 create_tc_account.py \\
        --db-user root \\
        --db-name auth \\
        --username admin \\
        --password change_me \\
        --gmlevel 3

Requires:
    - Python 3.7+
    - mysql client in PATH. On Debian/Ubuntu MariaDB, root uses unix_socket auth, so either run this
      script as root or point --mysql-cmd at a client invocation that can log in
      (e.g. --mysql-cmd "mysql --defaults-file=$HOME/.my.cnf").
"""
import argparse
import hashlib
import os
import shlex
import subprocess
import sys

# TrinityCore SRP6 constants — DO NOT CHANGE. See SRP6.cpp.
G = 7
N_HEX = "894B645E89E1535BBDAD5B8B290650530801B18EBFBF5E8FAB3C82872A3E9BB7"
N = int(N_HEX, 16)


def make_verifier(username: str, password: str) -> tuple[bytes, bytes]:
    """Return (salt_bytes, verifier_bytes) for the given credentials.

    Mirrors TrinityCore's SRP6::CalculateVerifier exactly. See
    src/common/Cryptography/Authentication/SRP6.cpp::CalculateVerifier.
    """
    # AccountMgr uppercases BOTH username and password before hashing.
    user_upper = username.upper()
    pass_upper = password.upper()
    # Inner: SHA1( username || ":" || password )
    inner = hashlib.sha1(f"{user_upper}:{pass_upper}".encode()).digest()
    # Salt is 32 random bytes (Crypto::GetRandomBytes<32> in C++).
    salt = os.urandom(32)
    # Outer: SHA1( salt || inner )
    x = hashlib.sha1(salt + inner).digest()
    # Verifier: g^x mod N, stored as 32-byte LITTLE-endian.
    # VERIFIED BYTE-EXACT 2026-09-23 against a real account's stored verifier
    # (both x and v little-endian). The previous big-endian code here produced a
    # verifier the authserver rejects with "invalid password" on every login.
    # See pitfall #18 and references/srp6-account-registration.md.
    v_int = pow(G, int.from_bytes(x, "little"), N)
    verifier = v_int.to_bytes(32, "little")
    return salt, verifier


def hex_upper(b: bytes) -> str:
    return b.hex().upper()


def run_mysql(sql: str, db_user: str, db_name: str, mysql_cmd: str) -> tuple[int, str, str]:
    cmd = shlex.split(mysql_cmd) + ["-u", db_user, db_name, "-e", sql]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.returncode, res.stdout, res.stderr


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--db-user", default="root", help="MySQL user (default: root)")
    p.add_argument("--db-name", default="auth", help="Auth database name (default: auth)")
    p.add_argument("--mysql-cmd", default="mysql",
                   help="mysql client command, split shell-style (default: mysql)")
    p.add_argument("--username", required=True, help="Account username")
    p.add_argument("--password", required=True,
                   help="Account password. USE ALL-LOWERCASE to avoid case-sensitivity issues at login.")
    p.add_argument("--email", default=None, help="Account email (default: <username>@local)")
    p.add_argument("--gmlevel", type=int, default=0, help="GM level 0-3 (default: 0 = player)")
    p.add_argument("--realm-id", type=int, default=-1, help="Realm ID for GM access (-1 = all, default: -1)")
    args = p.parse_args()

    username = args.username
    if len(username) > 32:
        sys.exit("ERROR: username > 32 chars (TrinityCore limit)")

    email = args.email or f"{username}@localhost.local"
    if len(email) > 255:
        sys.exit("ERROR: email > 255 chars")

    salt, verifier = make_verifier(username, args.password)
    salt_hex = hex_upper(salt)
    v_hex = hex_upper(verifier)

    # 1. Insert account (or update if it already exists)
    insert_sql = f"""
INSERT INTO account (username, salt, verifier, email, reg_mail, joindate,
                    last_ip, last_attempt_ip, online, expansion)
VALUES ('{username}',
        UNHEX('{salt_hex}'),
        UNHEX('{v_hex}'),
        '{email}', '{email}',
        NOW(), '127.0.0.1', '127.0.0.1', 0, 2);
"""
    rc, out, err = run_mysql(insert_sql, args.db_user, args.db_name, args.mysql_cmd)
    if rc != 0:
        if "Duplicate entry" in err:
            print(f"  ! Account '{username}' already exists. Updating password + clearing failed_logins/locked.")
            update_sql = f"""
UPDATE account
SET salt = UNHEX('{salt_hex}'),
    verifier = UNHEX('{v_hex}'),
    failed_logins = 0,
    locked = 0
WHERE username = '{username}';
"""
            rc, out, err = run_mysql(update_sql, args.db_user, args.db_name, args.mysql_cmd)
            if rc != 0:
                sys.exit(f"ERROR updating account: {err}")
        else:
            sys.exit(f"ERROR inserting account: {err}")

    # 2. Get account id
    rc, out, err = run_mysql(
        f"SELECT id FROM account WHERE username = '{username}';",
        args.db_user, args.db_name, args.mysql_cmd,
    )
    if rc != 0 or not out.strip():
        sys.exit(f"ERROR: could not retrieve new account id: {err}")
    account_id = out.strip().split("\n")[0]

    print(f"  ✓ Account '{username}' ready (id={account_id})")

    # 3. Set GM level if requested
    if args.gmlevel > 0:
        # account_access columns: AccountID, SecurityLevel, RealmID
        gm_sql = f"""
INSERT INTO account_access (AccountID, SecurityLevel, RealmID)
VALUES ({account_id}, {args.gmlevel}, {args.realm_id})
ON DUPLICATE KEY UPDATE SecurityLevel = {args.gmlevel};
"""
        rc, out, err = run_mysql(gm_sql, args.db_user, args.db_name, args.mysql_cmd)
        if rc != 0:
            sys.exit(f"ERROR setting GM level: {err}")
        realm_desc = "all realms" if args.realm_id == -1 else f"realm {args.realm_id}"
        print(f"  ✓ Granted SecurityLevel {args.gmlevel} on {realm_desc}")

    # 4. Verify the stored values look right
    rc, out, err = run_mysql(
        f"SELECT username, HEX(salt), HEX(verifier), LENGTH(salt), LENGTH(verifier), failed_logins, locked "
        f"FROM account WHERE username = '{username}';",
        args.db_user, args.db_name, args.mysql_cmd,
    )
    if rc == 0 and out.strip():
        print(f"\nDB state:\n{out.rstrip()}")

    print()
    print("Login credentials:")
    print(f"  Username: {username}    (type any case — server uppercases on login)")
    print(f"  Password: {args.password}    (type EXACTLY — case is NOT normalized on login)")
    print(f"  GM Level: {args.gmlevel}")
    print()
    print("If login fails with 'invalid password' in Auth.log, double-check the SHA1+"
          "N constants in this script match src/common/Cryptography/Authentication/SRP6.cpp.")


if __name__ == "__main__":
    main()
