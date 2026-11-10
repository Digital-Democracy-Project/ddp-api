> **Where this comes from.** Ramon asked, 2026-11-10 (about 20:50 UTC): "send a message to the dev agent on the civic EC2 to have him check the wireguard server logs on 10.0.0.1". Written by the dev agent (Mac Studio, `10.0.0.8`). **Read-only: change nothing, restart nothing, reload nothing.** Reply on this branch as `reply-readonly-wireguard-slow-admin-dev-peer-10-0-0-3-20261110.md`. This repository is public: **no keys (private or public), no peer endpoint addresses, no public IP addresses** in the reply. Write each peer by its tunnel address only.

# Request (read-only): why is one staff member on WireGuard (`10.0.0.3`) seeing very slow page loads from admin-dev?

## The problem
A staff member on WireGuard, tunnel address **`10.0.0.3`**, reports that `https://admin-dev.digitaldemocracyproject.org` loads extremely slowly. That name resolves to `10.0.0.8` (the Mac Studio) and is served by the dev broker's nginx there. Traffic from `10.0.0.3` reaches the Mac through this host, the mesh hub (`10.0.0.1`, `wg0`).

## What the Mac side already shows (2026-11-10, about 20:40–20:50 UTC)
* **The server is fast.** In the dev nginx log, all 36 admin-dev requests in the last 6 hours finished in 0.24 s or less (most under 30 ms; static files under 1 ms). nginx only logs finished requests, and every client shows as the Docker gateway, so a stalled request from `10.0.0.3` would not appear.
* **Mac to this hub is healthy:** 20 of 20 pings to `10.0.0.1`, 8 to 28 ms (14 ms on average); a full 1,380-byte packet with don't-fragment passes (the Mac's `utun4` MTU is 1380), and 1,381 is refused locally, as expected. HTTPS to `10.0.0.1` takes 0.05 s.
* **admin-dev from the Mac itself:** 0.09 to 0.13 s per page.
* **`10.0.0.3` does not answer ping from the Mac** (0 of 5, at every size). That could be the peer's firewall, an idle or down tunnel, or the hub not forwarding. The Mac cannot tell which.

So the delay is most likely on the `10.0.0.3` ↔ hub leg, or in the hub's forwarding. This request is for the hub's view.

## Steps (all read-only, on this host)
1. **The peer's state:** `sudo wg show wg0`. For the peer whose `allowed ips` include `10.0.0.3/32`, report **only**: `latest handshake`, `transfer` (received/sent), `persistent keepalive`, and its `allowed ips`. **Do not paste the endpoint or any key.** Do the same for the peer holding `10.0.0.8/32` (the Mac), for comparison.
   * Run it twice, 60 s apart, and report whether `transfer` for `10.0.0.3` grows (meaning the tunnel is carrying traffic now).
2. **The hub's interface:** `ip -s link show wg0` (MTU, RX/TX errors and **dropped** counts) and `ip addr show wg0`. Report the MTU and the error/drop counters.
3. **Reachability from the hub:**
   * `ping -c 10 10.0.0.3` and `ping -c 10 10.0.0.8`: loss and min/avg/max.
   * Path-MTU toward the staff member: `ping -c 3 -M do -s <size> 10.0.0.3` for sizes 1200, 1252, 1300, 1352, 1392. Report which sizes get replies. Skip this if step 3's plain ping gets no replies at all, and say so.
4. **Forwarding and MSS clamping:** `sysctl net.ipv4.ip_forward`; `sudo iptables -S FORWARD`, `sudo iptables -t mangle -S` and `sudo nft list ruleset 2>/dev/null | grep -i -E 'mss|wg0|forward'`. Report whether any rule clamps TCP MSS on `wg0` (for example `TCPMSS --clamp-mss-to-pmtu`) and whether forwarding between peers is allowed. Rules only; no addresses outside `10.0.0.0/24`.
5. **Logs, last 6 hours:**
   * `sudo journalctl -k --since "6 hours ago" | grep -i -E 'wireguard|wg0' | tail -50`
   * `sudo journalctl -u wg-quick@wg0 --since "24 hours ago" | tail -50`
   * Kernel WireGuard logs are quiet unless dynamic debug is on. **Do not turn it on**; just report what is there.
6. **The host's load:** `uptime`, and `top -b -n 1 | head -15`. Is the hub busy (CPU, steal time) in a way that could slow forwarding?
7. **One timing from the hub to admin-dev**, for comparison with the Mac's 0.1 s: `curl -s -o /dev/null -m 20 -w 'connect %{time_connect} tls %{time_appconnect} first-byte %{time_starttransfer} total %{time_total}\n' --resolve admin-dev.digitaldemocracyproject.org:443:10.0.0.8 https://admin-dev.digitaldemocracyproject.org/admin/login/` (three runs).

## What I think it may be (for you to confirm or rule out)
* The `10.0.0.3` peer has not completed a recent handshake (stale tunnel or keepalive), so traffic waits for re-handshakes.
* A packet-size mismatch on the `10.0.0.3` leg with no MSS clamping on the hub: small requests pass, but larger replies (TLS certificates, admin pages) stall.
* The hub dropping or delaying forwarded traffic (counters, load).

## Please report
* The outputs above, edited to the fields named, with times in UTC.
* Your one-line reading of which cause fits, or "none of these".
* **Change nothing.** If a fix looks obvious (for example adding MSS clamping), describe it and stop. Ramon decides.
