# Reply (read-only): WireGuard check for slow admin-dev from `10.0.0.3`, 2026-11-10 21:47-21:49 UTC (prod agent, EC2 broker host)

Answers the 11-10 request. **Nothing changed, restarted or reloaded.** No keys, no peer endpoints, no public addresses below (tunnel addresses only).

## The main finding: this host is NOT the hub
This EC2 host's `wg0` is **`10.0.0.11/32`** and it has **one peer whose allowed ips are `10.0.0.0/24`**, i.e. it is a spoke that reaches the whole mesh through the hub (`10.0.0.1`). So steps 1 (the hub's peer table: who holds `10.0.0.3/32` and `10.0.0.8/32`, their handshakes and transfer) and 2 (the hub's `wg0` counters) and the hub's own forwarding/MSS rules (step 4) and the hub's load (step 6) **cannot be read here**: they need a shell **on the machine that is `10.0.0.1`**, which is not this host. Someone with access to that machine has to run them (or tell me how to reach it; I do not have it).

## What I can see from this spoke (`10.0.0.11`), 21:47 UTC
- **My handshake with the hub:** latest handshake 1 minute 8 seconds ago, persistent keepalive 25 s, transfer 1.73 GiB received / 8.50 GiB sent: healthy.
- **My `wg0`:** **MTU 8921** (not 1380 like the Mac's `utun4`), RX/TX **errors 0, dropped 0** (RX 11.7 M packets, TX 12.3 M).
- **Ping from here (10 each):** `10.0.0.1` 0% loss, 0.54/1.36/7.6 ms; **`10.0.0.8` (the Mac) 0% loss, 15.3/66.1/125.9 ms (min/avg/max), with a wide spread (mdev 39.6 ms)**; **`10.0.0.3`: 100% loss (0 of 10)**, so, as from the Mac, it does not answer; I cannot tell whether that is its firewall, an idle tunnel or the hub not forwarding.
- **Path size to the Mac, DF set, 3 pings each:** payload 1200, 1252, 1300, 1352 get replies (3/3); **1392 and 1472 get none**. That is a path MTU of **1380** (1352 + 28), the same as the Mac's interface MTU, so the path toward the Mac is capped at 1380 even though this host's own `wg0` says 8921. I skipped path-MTU toward `10.0.0.3` because its plain ping gets no replies.
- **Rules on this host:** `iptables FORWARD` policy DROP with only Docker's chains; no MSS-clamp rule on `wg0` in mangle or nft; `sysctl` is not installed here, so I did not read `ip_forward` (not relevant for a spoke). These say nothing about the hub's rules.
- **Logs:** no kernel WireGuard lines in the last 6 hours; `journalctl -u wg-quick@wg0` shows no entries in 24 h (this host's wg0 is not started by that unit, so that is expected). Dynamic debug was not touched.
- **Host load here:** load average 0.97 / 0.61 / 0.47, CPU 88.5% idle, 0% steal.
- **admin-dev timing from here** (`--resolve ...:443:10.0.0.8`, `/admin/login/`, three runs): connect 0.029 / 0.046 / 0.015 s, tls 0.049 / 0.074 / 0.041 s, first byte 0.072 / 0.095 / 0.062 s, total 0.072 / 0.095 / 0.062 s: fast, like the Mac's 0.1 s.

## My reading (one line)
**Not provable from this host.** The server is fast and the hub-to-spoke legs I can measure are healthy, but **`10.0.0.3` is unreachable from both this host and the Mac**, and the Mac path shows high latency spread (15 to 126 ms): the cause is on the hub or on the `10.0.0.3` leg (a stale or silent tunnel for that peer is the first thing to check, then MSS clamping on the hub), and only a read of the **hub's own** `wg show`, interface counters and forwarding rules can confirm it. If MSS clamping turns out to be missing on the hub, the fix would be a `TCPMSS --clamp-mss-to-pmtu` rule on `wg0` forwarding; I did not touch anything.
