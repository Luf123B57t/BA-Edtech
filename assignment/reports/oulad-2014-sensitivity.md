# TASK-103 — OULAD2014 post-freeze sensitivity

Config SHA256=0024978d06d977e11fd540103aa68defd7f7f52609ec374509c0c3e1323c6b27; freeze SHA256=403548e1bcdbee354d0632c47d72545a1f78b50792f24a76b05ba119f8671037; observed SHA256=2765d1963b2fb2804f1238ea26d7ff77fb52d05fbd0c0394a90a4aba56b45b9c.

Freeze persisted at 2026-11-17T09:49:43.327959+00:00; sensitivity2014 started at 2026-11-17T09:54:16.295083+00:00; creator=AI implementation authorized by user, not student-authorship claim. Prior exposure: descriptive audit2026-11-16 and TASK-102; not a blinded holdout. Full-snapshot integrity/schema/reconciliation được verify trước freeze, không dùng2014 fitting/tuning.

| Course/run | Known signups | Frozen2013 volume | Volume difference | ±20%diagnostic | Profile TV | Pre-start share | Outside2013support share | Zero/mask rate | CCC fallback |
|---|---:|---:|---:|---|---:|---:|---:|---|---|
| AAA/2014J | 365 | 383.000 | -4.70% | WITHIN_DIAGNOSTIC | 0.5069 | 98.9041% | 0.0000% | 2.1856/3.3486 | False |
| BBB/2014B | 1608 | 2000.500 | -19.62% | WITHIN_DIAGNOSTIC | 0.3893 | 99.1915% | 0.2488% | 3.9802/8.6919 | False |
| BBB/2014J | 2291 | 2000.500 | 14.52% | WITHIN_DIAGNOSTIC | 0.3409 | 97.5557% | 0.0000% | 11.0144/16.8456 | False |
| CCC/2014B | 1931 | 1501.222 | 28.63% | MISMATCH | 0.3942 | 99.7929% | 0.1554% | 5.9415/8.4693 | True |
| CCC/2014J | 2495 | 1501.222 | 66.20% | MISMATCH | 0.3043 | 99.4790% | 0.0000% | 12.8608/18.6194 | True |
| DDD/2014B | 1225 | 1616.000 | -24.20% | MISMATCH | 0.3934 | 99.5102% | 0.0000% | 3.1654/7.4695 | False |
| DDD/2014J | 1800 | 1616.000 | 11.39% | WITHIN_DIAGNOSTIC | 0.3444 | 99.7778% | 0.0000% | 10.1695/13.7405 | False |
| EEE/2014B | 694 | 1050.000 | -33.90% | MISMATCH | 0.4712 | 99.7118% | 0.0000% | 2.4097/4.9571 | False |
| EEE/2014J | 1188 | 1050.000 | 13.14% | WITHIN_DIAGNOSTIC | 0.3897 | 99.4108% | 0.0000% | 4.9500/9.5040 | False |
| FFF/2014B | 1495 | 1946.500 | -23.20% | MISMATCH | 0.3948 | 99.1304% | 0.0000% | 4.3208/8.5429 | False |
| FFF/2014J | 2363 | 1946.500 | 21.40% | MISMATCH | 0.3057 | 99.7884% | 0.0000% | 8.8502/18.1769 | False |
| GGG/2014B | 833 | 952.000 | -12.50% | WITHIN_DIAGNOSTIC | 0.5593 | 99.7599% | 0.0000% | 3.7692/8.0874 | False |
| GGG/2014J | 749 | 952.000 | -21.32% | MISMATCH | 0.5576 | 94.1255% | 0.0000% | 4.2557/6.5702 | False |

13runs2014/19037dated records; volume mismatch=7/13 theo proposed±20%, không sửa prior hoặc nới threshold sau khi xem2014. TV=0.5×sum|PMF2013−PMF2014| trên union relative support, giữ mass2014 ngoài train support; không renormalize/truncate để che mismatch. B/J giữ tách riêng, không absolute calendar. Zero/mask rates là signups/window-days vs signups/active-days, không estimates true missing demand; 45undated vẫn quarantine theo TASK-102 metadata.

Đây là distributional sensitivity sau freeze, không blinded holdout, model accuracy, causal effect hoặc external-generalization proof. Config/parameter hashes giữ nguyên sau sensitivity; nếu đổi prior/assumptions cần version/evaluation mới, không overwrite freeze hoặc retune từ2014. Q-004/Q-011 PENDING.
