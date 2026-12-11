# TASK-103 — Kiểm chứng simulation

Config SHA256=0024978d06d977e11fd540103aa68defd7f7f52609ec374509c0c3e1323c6b27; freeze SHA256=403548e1bcdbee354d0632c47d72545a1f78b50792f24a76b05ba119f8671037; observed SHA256=2765d1963b2fb2804f1238ea26d7ff77fb52d05fbd0c0394a90a4aba56b45b9c.

[Synthetic Parquet](../data/derived/synthetic-enrollment.parquet): SHA256=e719f15b07eb432f4bd329c061f733e2051f5e87b136b75429500cc38262c6f0;7672rows/27columns; 7courses×1096days,2024-01-01..2026-12-31. SYNTHETIC/ASSUMED_CALENDAR, không observed history.

Calibration chỉ2013:9runs/13511dated signups. Volume=mean run totals; profile=count-weighted empirical PMF trên support2013. CCC không có2013, volume=pooled mean9runs, profile=pooled event counts, không lấy2014. Zero-vs-mask không đổi totals/PMF khi dùng count weighting; thay đổi rate denominator, không impute undated.

| Course | Prior volume | CCC fallback | Realized export total | Expected export total | Realized/expected−1 |
|---|---:|---|---:|---:|---:|
| AAA | 383.000000 | False | 2548 | 2526.040 | 0.869% |
| BBB | 2000.500000 | False | 13157 | 13152.525 | 0.034% |
| CCC | 1501.222222 | True | 9788 | 9876.037 | -0.891% |
| DDD | 1616.000000 | False | 10716 | 10640.502 | 0.710% |
| EEE | 1050.000000 | False | 7090 | 6907.772 | 2.638% |
| FFF | 1946.500000 | False | 12720 | 12805.121 | -0.665% |
| GGG | 952.000000 | False | 6228 | 6250.586 | -0.361% |

## Mechanism ablation

| Effect disabled | Changed rows | L1 change |
|---|---:|---:|
| trend | 6125 | 5406.209377 |
| weekly | 6132 | 4400.972063 |
| semester_start | 6132 | 1482.193215 |
| semester_end | 6132 | 1253.629658 |
| holiday | 5841 | 747.244385 |
| campaign | 6132 | 4632.569816 |
| noise | 4900 | 13531.000000 |

Bỏ từng effect và giữ prior cố định; so expected_rate, riêng noise so integer target với deterministic nearest-integer. Đây là kiểm cơ chế generator, không causal inference hoặc independent forecast accuracy. Full-cohort seasonal normalization giữ volume quanh prior, trend thay volume chậm; không normalize lại partial cohort sau khi cắt export window.

| Scenario effect strength | Total expected | L1 change vs main |
|---:|---:|---:|
| 0.5 | 59433.435 | 4646.499 |
| 2.0 | 67575.221 | 9780.838 |

Fully covered cohorts=21;partial cohorts=42; max expected-volume deviation=11.525% vs proposed20% diagnostic A-023. Đây là expected full-cohort volumes, không realized cohort attribution vì exported target là Poisson tổng contributions/ngày. Realized/expected export totals report riêng ở bảng. Empirical2013 profile reconstruction là by-construction, không independent realism validation.

Padding322days hai bên; cohorts ngoài exported start/end có thể đóng góp bên trong, events/partial/full volumes và normalizer trong metadata oulad_task103. Calendar startFeb1/Oct1, duration250days, holiday/campaign schedules và factors đều ASSUMED. Không suy weekday/campaign effect thật từ OULAD.

Test evidence/state tại [review TASK-103](../specs/review-report.md#task-103--kết-quả-thực-chạy); report generated không tự nhận tests PASS. Seed43/44 chỉ stress, không independent histories. Q-004/Q-011 PENDING; không model accuracy/external validity/ROI claim.
