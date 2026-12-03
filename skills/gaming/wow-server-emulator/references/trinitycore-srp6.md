# TrinityCore SRP6 Account Authentication — Reference

Complete technical details for creating TrinityCore accounts and debugging SRP6
authentication failures. Most of this info was reverse-engineered from the
TrinityCore source in `src/common/Cryptography/Authentication/SRP6.cpp` and
`src/server/authserver/Server/AuthSession.cpp`. Keep it in sync if you fork TC
and the algorithm changes.

## The Algorithm

TrinityCore uses **RFC 5054 SRP-6a with SHA-1** for password authentication.
Both the server's `SRP6::CalculateVerifier` and the WoW client's login flow
use the same constants and hash function.

### Constants (DO NOT CHANGE)

```cpp
g = 7
N = 0x894B645E89E1535BBDAD5B8B290650530801B18EBFBF5E8FAB3C82872A3E9BB7
        (64 hex chars = 32 bytes, written big-endian here as a number)
```

The 32-byte N is the exact constant from `SRP6::N`. There are near-duplicates
floating around the internet (e.g. one ending in `...08E3`) that are from
**different projects** and will silently produce wrong verifiers. Always verify
against the source:

```bash
grep -A 1 "const SRP6::N =" src/common/Cryptography/Authentication/SRP6.cpp
```

### Registration (verifier creation)

From `SRP6::CalculateVerifier`:

```cpp
v = g ^ H(salt || H(username || ":" || password)) mod N
```

Where:
- `H` is SHA-1
- `salt` is 32 random bytes
- `username` and `password` are **UPPERCASED** before hashing via
  `Utf8ToUpperOnlyLatin` (see `AccountMgr::CreateAccount`)
- `x` is read from the SHA-1 digest as a **little-endian** integer, and the verifier is stored as a 32-byte
  **little-endian** integer (`BigNumber::ToByteArray<32>()` defaults to little-endian)

### Login (verifier verification)

The WoW client computes:
- `x_client = SHA1(salt || SHA1(USERNAME || ":" || typed_password))`
- `M1_client = SHA1(NgHash || I || s || A || B || K)` — proof to send to server

The server, knowing the verifier but NOT the password, computes:
- Recovers `x_server` implicitly via the verifier
- `M1_server = SHA1(NgHash || I || s || A || B || K)`

For the proofs to match, the client and server must derive the same `x`.
Since the server's verifier was hashed with `UPPER(password)`, the client's
proof — computed with the raw typed password — will only match if the user
types the password in the exact case used at registration.

## The Case-Sensitivity Footgun

| Action | AccountMgr | AuthSession |
|--------|------------|-------------|
| Uppercase `username` at creation | ✅ | — |
| Uppercase `password` at creation | ✅ | — |
| Uppercase `username` at login | — | ✅ (users can type any case) |
| Uppercase `password` at login | — | ❌ (must be exact) |

**Always register accounts with an all-lowercase password.** This avoids the
case-sensitivity pitfall and makes the credentials easy to share with
coworkers / friends.

## Diagnosing "Invalid Password" Errors

Symptom in `Auth.log`:
```
'1.2.3.4:54321' [AuthChallenge] account ADMIN tried to login with invalid password!
```

(The client usually reports this as `LOGIN_UNKNOWN_ACCOUNT` because TC collapses
multiple failure modes into a single response code for security.)

Causes in order of likelihood:

1. **Wrong hash function** — most common. TC uses SHA-1, not SHA-256 or
   SHA-512. Both produce 32-byte digests which makes this easy to miscode.
2. **Wrong N constant** — easy to copy from a different emulator's docs.
   Re-check against `SRP6::N` in the source.
3. **Wrong endianness** — verifier must be stored as 32-byte **little-endian**, and `x` is
   decoded little-endian too: `int.from_bytes(x, 'little')` / `v.to_bytes(32, 'little')` in Python
   (`ToByteArray<32>()` in TC's BigNumber defaults to `littleEndian = true`). Big-endian is the most
   common mistake after SHA-256: every login fails with "invalid password" while the account is found.
4. **Wrong column lengths** — `salt` and `verifier` columns are `binary(32)`.
   If you stored a hex string, MySQL will pad/trim it.
5. **Case mismatch** — user typed a mixed-case password but it was
   registered in a different case.
6. **Stale `failed_logins` or `locked=1`** — the account got locked from
   earlier failed attempts. Reset with:
   ```sql
   UPDATE account SET failed_logins = 0, locked = 0 WHERE username = '...';
   ```
7. **Account genuinely not created** — confirm:
   ```sql
   SELECT username, HEX(salt), HEX(verifier), LENGTH(salt), LENGTH(verifier)
   FROM account WHERE username = '...';
   ```
   Both `LENGTH(salt)` and `LENGTH(verifier)` must be `32`.

## Python Reference Implementation

```python
import hashlib, os

G = 7
N = int("894B645E89E1535BBDAD5B8B290650530801B18EBFBF5E8FAB3C82872A3E9BB7", 16)

def make_verifier(username: str, password: str) -> tuple[bytes, bytes]:
    inner = hashlib.sha1(f"{username.upper()}:{password.upper()}".encode()).digest()
    salt = os.urandom(32)
    x = hashlib.sha1(salt + inner).digest()
    # Both x and v are LITTLE-endian (verified byte-exact against a TC-created account, 2026-09-23)
    v = pow(G, int.from_bytes(x, "little"), N).to_bytes(32, "little")
    return salt, v
```

This matches `SRP6::CalculateVerifier` byte-for-byte. The full CLI tool
(handles INSERT/UPDATE, GM-level grant, post-write verification, error
recovery) lives at `scripts/create_tc_account.py`.

## WoW Client-Side Equivalent (for context)

The 3.3.5a client's login flow is in `Wow.exe`'s `CDataStore` /
`CLogin` / `CRealmlist` classes (community reverse-engineered). The key fact:
**the client uses the same SHA-1 + N constants** as the server, so a correctly
hashed account is accepted by the client without further work.

If you ever need to debug the client side, the auth protocol is the
"GRUNT" protocol (first byte 0x00 for WotLK; 0x40 for Battle.net clients).
The WoW client sends the SRP6 `A` ephemeral public key in `CMD_AUTH_LOGON_PROOF`
along with the proof `M1`; the server replies with its `B`, its computed `M2`,
and (on success) the session key.
