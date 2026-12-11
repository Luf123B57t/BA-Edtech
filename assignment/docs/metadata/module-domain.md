# TASK-103 — Published-domain metadata

Nguồn: Kuzilek, Hlosta & Zdrahal(2017), [OULAD paper Table1](https://pmc.ncbi.nlm.nih.gov/articles/PMC5704676/), DOI10.1038/sdata.2017.171. External metadata đã verify ở round2 ngày2026-11-17, không network lại trong TASK-103; không phải cột CSV hoặc detailed subject taxonomy.

| course_code / code_module | published_domain | published_domain_source | module_domain_mapping_version |
|---|---|---|---|
| AAA | Social Sciences | EXTERNAL_VERIFIED_PAPER_TABLE_1 | OULAD_2017_TABLE_1 |
| BBB | Social Sciences | EXTERNAL_VERIFIED_PAPER_TABLE_1 | OULAD_2017_TABLE_1 |
| CCC | STEM | EXTERNAL_VERIFIED_PAPER_TABLE_1 | OULAD_2017_TABLE_1 |
| DDD | STEM | EXTERNAL_VERIFIED_PAPER_TABLE_1 | OULAD_2017_TABLE_1 |
| EEE | STEM | EXTERNAL_VERIFIED_PAPER_TABLE_1 | OULAD_2017_TABLE_1 |
| FFF | STEM | EXTERNAL_VERIFIED_PAPER_TABLE_1 | OULAD_2017_TABLE_1 |
| GGG | Social Sciences | EXTERNAL_VERIFIED_PAPER_TABLE_1 | OULAD_2017_TABLE_1 |

Mapping module→domain unique7/7. Synthetic day rows join M:1; unknown/duplicate/missing/wrong mapping rejected, row count và sum enrollment bảo toàn. Grouping chính STEM/Social Sciences; scenario_group=null, SIM_CAT optional bị tắt trong version này. Không suy platforms/course titles từ anonymized codes.

Observed Parquet TASK-102 giữ nguyên grain/code fields; metadata mapping ở task này không overwrite hoặc thêm cột vào artifact đã approved. Q-004 chỉ broad-domain/category rubric equivalence, vẫn PENDING; Q-011 business scope/ratios cũng PENDING. Mapping fact không thay instructor/business sign-off.

Implementation và test evidence: [simulate.py](../../src/data/simulate.py), [focused tests](../../tests/test_simulation.py), [review](../../specs/review-report.md#task-103--kết-quả-thực-chạy). Field-level source/version theo mọi synthetic row và metadata.
