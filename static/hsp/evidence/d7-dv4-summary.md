# D7 on dv4 (board, 8 Dec 2026, proven image f67e5827, warm state, nothing changed on the board)
Method: docs/d7-benchmark-method.md; code benchmarks/crypto-mbx/crypto_mbx_d7.py + mbxio.c. One clock pair per batch of 1000 requests, 3 repetitions per cell; mean, 95% CI (t, n=3) over the repetitions.
Public built-in key only. All cells verified against hashlib / OpenSSL. Mailbox sequence 665 -> 34780 (limit 61440), FAIL_CNT 0, crypto state cleaned (only slot 0, built-in key).
Design version: dv4 (formal: P1c proved in the model; M16 undecided; mailbox link bounded only; dv4 not fully verified). Evidence class: board measurement, observation, not a bound.

## Measured costs (ns): timer read pair 1325 (the old per-request method paid this twice per request), APB read 221, APB write 141 (back-to-back, writes are posted)

## Per-request cells (us per request, mean +- 95% CI)
| cell | bytes | us/request | +-CI | APB accesses | transport est. us | remainder (tag check + service) us | client CPU us (10 ms tick) | verified |
|---|---|---|---|---|---|---|---|---|
| ping_no_crypto | 0 | 4.438 | 0.080 | 26.0 | 4.71 | -0.27 | 3.33 | True |
| status_auth_only | 0 | 9.211 | 0.103 | 43.0 | 7.77 | 1.44 | 10.00 | True |
| sha256_oneshot_64B | 64 | 18.868 | 0.174 | 90.9 | 16.45 | 2.42 | 16.67 | True |
| sha256_stream_64B | 64 | 15.267 | 0.040 | 74.9 | 13.56 | 1.70 | 13.33 | True |
| hmac_sha256_stream_64B | 64 | 15.257 | 0.039 | 74.9 | 13.56 | 1.70 | 16.67 | True |
| hmac_sha256_oneshot_60B | 60 | 23.691 | 0.116 | 112.8 | 20.42 | 3.27 | 23.33 | True |
| aes128_cbc_enc_32B | 32 | 17.291 | 0.392 | 82.9 | 15.01 | 2.28 | 13.33 | True |
| aes128_ecb_enc_48B | 48 | 19.485 | 0.372 | 92.9 | 16.81 | 2.67 | 20.00 | True |
| aes256_cbc_enc_32B | 32 | 18.128 | 0.236 | 86.8 | 15.72 | 2.41 | 20.00 | True |
| aes256_ecb_enc_48B | 48 | 20.738 | 0.035 | 98.8 | 17.89 | 2.85 | 20.00 | True |

## SHA-256 stream size sweep (64-byte HASH_UPDATE frames), mailbox vs OpenSSL on the same U54
| size | requests | us (mean) | +-CI | mailbox MB/s | OpenSSL MB/s | verified |
|---|---|---|---|---|---|---|
| 1024 | 16 | 257.0 | 64.6 | 3.984 | 6.98 | True |
| 4096 | 64 | 960.7 | 1.4 | 4.264 | 7.45 | True |
| 16384 | 256 | 3890.0 | 10.8 | 4.212 | 7.55 | True |
| 65536 | 1024 | 15683.0 | 119.9 | 4.179 | 7.53 | True |

## Reading and limits
- CORRECTION (dv5 run, results/board/d7-dv5/summary.md): the statement below that transport is 85-90 % is wrong in magnitude; on dv5 the same STATUS request takes 4.5 us instead of 9.2 us, so the tag check was about half of it on dv4.
- (superseded) The transport (about 75-113 APB accesses per request, 26 for PING) is about 85-90 % of the request time; tag check plus service adds roughly 1.4-3.3 us. The mailbox is bound by register traffic, not by the crypto.
- The transport estimate uses back-to-back access costs, so it is an upper bound (PING remainder comes out negative: -0.27 us); the break-down is approximate. The mailbox cycle probes (D2 b) are not in dv4, so tag-check and service cycles are NOT measured separately.
- Client CPU time comes from a 10 ms clock tick: for the short cells it is coarse (the client busy-polls, so CPU ~ wall time); do not quote it as a precise figure.
- Sweep covers SHA-256 only (AES frames hold up to 48 bytes per request; no AES sweep). Throughput is flat at 4.0-4.3 MB/s from 1 KiB to 64 KiB: per-request cost dominates, and OpenSSL on the U54 runs at about 7.0-7.5 MB/s.
- dv5 comparison: run the same command after the power cycle (plan in docs/d7-benchmark-method.md addendum); the mailbox sequence counter restarts at 0 after a power cycle.
