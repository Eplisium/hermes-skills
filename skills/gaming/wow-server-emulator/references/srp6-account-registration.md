# TrinityCore SRP6 — Bit-Exact Account Registration

When you need to create TrinityCore accounts directly in the `valkyrie_auth.account` table (bypassing `account create` because the worldserver console is hard to reach via stdin or you want to script registrations), you MUST match TC's exact algorithm or every login fails with `[AuthChallenge] account X tried to login with invalid password!` even though the account is found.

## The Algorithm

From `src/common/Cryptography/Authentication/SRP6.cpp`:

```cpp
// v = g ^ H(salt || H(UP(username) || ':' || UP(password))) mod N
return _g.ModExp(
    SHA1::GetDigestOf(
        salt,
        SHA1::GetDigestOf(username, ":", password)
    )
, _N).ToByteArray<32>();
```

Parameters:
- `g = 7` (1 byte)
- `N = 894B645E89E1535BBDAD5B8B290650530801B18EBFBB5E8FAB3C82872A3E9BB7` (32 bytes, hex from `SRP6.cpp` line 28)
- Hash: SHA1 (not SHA256 — this trips up half the online guides)
- `username` and `password` MUST be passed through `Utf8ToUpperOnlyLatin` FIRST (per the comment in `SRP6.h` line 44–45 and the call in `AccountMgr.cpp` line 53–54)

## THE FOOTGUN — Byte Order

`BigNumber::ToByteArray<32>()` in `src/common/Cryptography/BigNumber.h` line 126:
```cpp
std::array<uint8, Size> ToByteArray(bool littleEndian = true) const
```

**It defaults to LITTLE-ENDIAN.** So the verifier stored in the DB is 32 bytes LITTLE-ENDIAN. Most online SRP6 references assume big-endian. If you compute:
```python
pow(g, x, N).to_bytes(32, 'big')  # WRONG — fails every login
```
…you get a byte-flipped verifier and every login fails with "invalid password" while the server happily finds the account.

**Correct Python:**
```python
pow(g, x, N).to_bytes(32, 'little')
```

## Login-Side Case Rules

- `AuthSession.cpp` line 200: `Utf8ToUpperOnlyLatin(Login)` — server uppercases the username it queries the DB with. WoW client also sends uppercase. So the user can type any case for the username.
- The password is NOT uppercased server-side. The client computes its SRP6 proof using the raw password the user typed. So the user MUST type the password in the EXACT case used at registration. Since registration uppercased, the user types ALREADY UPPERCASE.

Cleanest: register and type an all-caps or all-digit password.

## Bit-Exact C++ Generator (Recommended)

Python byte-order mistakes are easy to make. The most reliable path is a tiny C++ tool that links against TC's own `libcommon.a` and calls `SRP6::MakeRegistrationData` directly. The function does the uppercasing and byte order for you.

**File: `srp6_gen.cpp`**
```cpp
#include "SRP6.h"
#include "Util.h"  // for Utf8ToUpperOnlyLatin
#include <iostream>
#include <iomanip>
#include <string>

int main(int argc, char** argv)
{
    if (argc != 3) { std::cerr << "Usage: " << argv[0] << " <username> <password>\n"; return 1; }
    std::string username = argv[1];
    std::string password = argv[2];

    // AccountMgr uppercases both before calling MakeRegistrationData — do the same.
    Utf8ToUpperOnlyLatin(username);
    Utf8ToUpperOnlyLatin(password);

    auto [salt, verifier] = Trinity::Crypto::SRP6::MakeRegistrationData(username, password);

    std::cout << "Username (uppercased): " << username << "\n";
    std::cout << "Password (uppercased): " << password << "\n";
    std::cout << "Salt (hex):     ";
    for (uint8_t b : salt) std::cout << std::hex << std::setw(2) << std::setfill('0') << std::uppercase << (int)b;
    std::cout << "\n";
    std::cout << "Verifier (hex): ";
    for (uint8_t b : verifier) std::cout << std::hex << std::setw(2) << std::setfill('0') << std::uppercase << (int)b;
    std::cout << "\n";
    return 0;
}
```

**Build (from the TC source root):**
```bash
g++ -std=c++20 -c srp6_gen.cpp -o srp6_gen.o \
  -I src/common -I src/common/Cryptography -I src/common/Cryptography/Authentication \
  -I src/common/Utilities -I src/common/Debugging \
  -I dep/boost -I dep/openssl/include -I dep/utf8cpp \
  -DBOOST_ALL_NO_LIB

g++ -std=c++20 srp6_gen.o -o srp6_gen \
  -Wl,--start-group \
  /path/to/build/src/common/libcommon.a \
  /path/to/build/dep/fmt/libfmt.a \
  -Wl,--end-group \
  -lssl -lcrypto -lpthread -ldl
```

**Run:**
```bash
./srp6_gen admin VALKYRIE
# Output:
# Username (uppercased): ADMIN
# Password (uppercased): VALKYRIE
# Salt (hex):     5FBFA56D8111BCB2A9369BB2DC3B1FD497AF5095C87CC2403FCCFE0017067ED1
# Verifier (hex): A3695B6A229A618DEFCB6D558D2ED1A6561764791CCD8C38DD3CA6989F8BF35C
```

**Apply to DB:**
```sql
UPDATE account SET
  salt = UNHEX('5FBFA56D8111BCB2A9369BB2DC3B1FD497AF5095C87CC2403FCCFE0017067ED1'),
  verifier = UNHEX('A3695B6A229A618DEFCB6D558D2ED1A6561764791CCD8C38DD3CA6989F8BF35C'),
  failed_logins = 0,
  locked = 0
WHERE username = 'admin';
```

User logs in with `admin` / `VALKYRIE` (all caps).

## If You Still Get "Invalid Password" After Bit-Exact Registration

1. Confirm the auth log file: it's `<install_dir>/Auth.log`, not stdout. Empty stdout ≠ empty auth log.
2. Check the WoW client's `Logs/connection.log` — GRUNT state machine shows where it failed:
   - `LOGIN_STATE_FAILED result: LOGIN_UNKNOWN_ACCOUNT` is the client's generic message for any auth failure (even "invalid password" maps to this on the client)
3. Confirm username lookup is case-insensitive (it is — `AuthSession` uppercases).
4. Confirm `failed_logins` wasn't tripped from earlier bad attempts — locked accounts reject silently. Reset to 0.
5. Make sure you're not on a different WSL instance (IP changed on WSL restart). Verify the auth log shows the recent attempt.
6. Some ChromieCraft clients ship a custom realmlist.wtf that resets to the original server — patch with `chmod 444` or use the WSL2 IP (172.x.x.x) instead of 127.0.0.1.
