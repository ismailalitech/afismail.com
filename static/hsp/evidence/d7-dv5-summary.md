# D7 on dv5 (board, 8 Dec 2026; D5a 32-bit generation + D4 R2=MIDC=1, VERSION 0x10200) against dv4
Same code, same command, same board, after the power cycle (mailbox sequence 0 -> 34115, FAIL_CNT 0, crypto state cleaned). 1000 requests x 3 repetitions per cell, 95% CI over the repetitions. All cells verified against hashlib/OpenSSL.
dv5 is not fully verified (M16 undecided, mailbox link bounded only); the MIDC no-readback claim holds in the formal model only. Observation on one board, not a bound.

| cell | dv4 us | dv5 us | change | dv5 CI |
|---|---|---|---|---|
| ping_no_crypto | 4.438 | 4.424 | -0 % | 0.054 |
| status_auth_only | 9.211 | 4.533 | -51 % | 0.031 |
| sha256_oneshot_64B | 18.868 | 12.364 | -34 % | 0.750 |
| sha256_stream_64B | 15.267 | 9.277 | -39 % | 0.030 |
| hmac_sha256_stream_64B | 15.257 | 9.295 | -39 % | 0.074 |
| hmac_sha256_oneshot_60B | 23.691 | 15.296 | -35 % | 0.195 |
| aes128_cbc_enc_32B | 17.291 | 12.134 | -30 % | 0.071 |
| aes128_ecb_enc_48B | 19.485 | 14.169 | -27 % | 0.286 |
| aes256_cbc_enc_32B | 18.128 | 13.031 | -28 % | 0.059 |
| aes256_ecb_enc_48B | 20.738 | 15.447 | -26 % | 0.071 |

| SHA-256 stream size | dv4 MB/s | dv5 MB/s | OpenSSL U54 MB/s |
|---|---|---|---|
| 1024 | 3.98 | 7.03 | 6.98 |
| 4096 | 4.26 | 7.06 | 7.45 |
| 16384 | 4.21 | 7.01 | 7.57 |
| 65536 | 4.18 | 6.86 | 7.60 |

## Reading (and a correction to the dv4 break-down)
- PING (no tag check) is unchanged (4.44 vs 4.42 us). Every request with a tag check is 4.7-6.5 us cheaper on dv5: STATUS 9.21 -> 4.53 us (-51 %). So on dv4 the tag check cost about 4.7 us per request, and on dv5 (R2 two rounds per clock + MIDC pad-state cache) it is close to zero. The SHA-256 stream reaches 7.0 MB/s, level with OpenSSL on the U54 (7.0-7.5 MB/s), against 4.0-4.3 MB/s on dv4.
- This corrects results/board/d7-dv4/summary.md: the estimate there (transport 85-90 %, tag check + service 1.4-3.3 us) used isolated back-to-back access costs and is wrong in magnitude; the dv4 vs dv5 difference shows the tag check was about half of a 43-access STATUS request. The remaining dv5 time (about 4.4-4.5 us for PING/STATUS) is the transport floor. Which part of the 4.7 us comes from R2 and which from MIDC is not separated (one build with both).
- The 32-bit generation (D5a) does not touch the mailbox cells. The mailbox cycle probes are still not in the design, so tag-check/service cycles are inferred from the dv4/dv5 difference, not read from a counter.
