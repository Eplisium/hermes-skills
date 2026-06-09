# WSL2 Networking for Windows → WSL2 WoW Server

## TL;DR

When the WoW server runs in WSL2 and the WoW client runs on the Windows host:

1. **Find the WSL2 IP** with `hostname -I` (typically `172.x.x.x`)
2. **Bind server processes to `0.0.0.0`** in authserver.conf and worldserver.conf
3. **Set the client's realmlist to that WSL2 IP** — NOT `127.0.0.1`
4. **Set the auth DB `realmlist.address` to that same WSL2 IP**

## Why `127.0.0.1` doesn't work

WSL2 runs in a lightweight Hyper-V VM. The Windows host and the WSL2 VM have
**separate network stacks** with separate loopback interfaces.

- `127.0.0.1` on **Windows** = Windows loopback
- `127.0.0.1` on **WSL2** = WSL2 loopback

The two are NOT bridged. A Windows process connecting to `127.0.0.1:8085`
hits the Windows loopback, not your WSL2 worldserver.

WSL2's `localhostForwarding` setting (default: true) handles some cases for
servers binding to `0.0.0.0`, but it is **unreliable for WoW's auth
handshake** because the auth server tells the client to redirect to the
realm address from the `realmlist` table — and if that address is `127.0.0.1`
or `localhost`, the client tries to reach the Windows loopback and fails.

## Setup recipe

```bash
# 1. Find WSL2 eth0 IP
hostname -I
# e.g. 172.20.48.10

# 2. Bind authserver and worldserver to 0.0.0.0
#    in /etc/<realm>/authserver.conf and worldserver.conf:
BindIP = "0.0.0.0"

# 3. Set the realm address in the auth DB
sudo mysql <auth_db> -e "
UPDATE realmlist
SET address = '172.20.48.10',
    localAddress = '127.0.0.1',
    localSubnetMask = '255.255.255.0'
WHERE id = 1;
"

# 4. Update the Windows client's realmlist
#    D:\Games\WoW-3.3.5\Data\enUS\realmlist.wtf
#    -> set realmlist 172.20.48.10
```

`localAddress` is what the *server* uses to connect back to the worldserver
during realm redirect — it should stay `127.0.0.1` (the WSL2 internal address
is fine because the server process is the one doing the redirect, and it's
inside WSL2).

`address` is what the *client* gets back in the realm list — must be the
WSL2 IP reachable from Windows.

## Windows Firewall

First connection attempt may be blocked by Windows Defender Firewall. The
prompt is:

```
Windows Defender Firewall has blocked some features of this app
```

→ Click "Allow access" for both Private and Domain networks. Or pre-emptively:

```powershell
# Run in an elevated PowerShell on Windows
New-NetFirewallRule -DisplayName "WoW Auth" -Direction Inbound -LocalPort 3724 -Protocol TCP -Action Allow
New-NetFirewallRule -DisplayName "WoW World" -Direction Inbound -LocalPort 8085 -Protocol TCP -Action Allow
```

## Verifying connectivity

From WSL2:

```bash
# Both should succeed
(echo > /dev/tcp/127.0.0.1/3724) && echo "auth OK"
(echo > /dev/tcp/172.20.48.10/8085) && echo "world OK"
```

From Windows (PowerShell):

```powershell
Test-NetConnection -ComputerName 172.20.48.10 -Port 3724
Test-NetConnection -ComputerName 172.20.48.10 -Port 8085
```

Both should report `TcpTestSucceeded: True`.

## WSL2 IP is dynamic

The WSL2 eth0 IP can change across reboots or after `wsl --shutdown`. For a
LAN-only server this is fine — re-run `hostname -I` and update the client.
For a stable IP:

- **Option A:** Add a `wsl.conf` entry to pin the IP (Windows 11 22H2+).
- **Option B:** Use Windows-side port forwarding: `netsh interface portproxy add v4tov4 listenport=3724 listenaddress=0.0.0.0 connectport=3724 connectaddress=172.20.48.10` — then realmlist can stay at `127.0.0.1` on Windows.
- **Option C:** Use Tailscale/ZeroTier to give WSL2 a stable IP that survives reboots.
- **Option D:** Bind the server to a port on `0.0.0.0` and rely on Windows
  automatic `localhost` forwarding (works in most cases for `127.0.0.1`
  realmlist, but see "Why `127.0.0.1` doesn't work" above for the corner case).

For a dev server the dynamic IP + occasional realmlist edit is usually fine.

## Gotcha: WSL2 → Windows host connectivity from inside WSL2

If a WoW server in WSL2 needs to call out to a Windows-side service
(uncommon for WoW emulators, but possible), the magic IP is the gateway IP
in `ip route | head -1` output — typically `172.18.0.1` for the default
WSL2 NAT.
