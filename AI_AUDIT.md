AI_AUDIT— Team AI Verification Log
CS 4379H Cryptography, Fall 2026
Team name / number: Group 4
Paper: Mohammadi et al., "Securing Healthcare with Deep Learning: A CNN-Based Model for medical IoT Threat Detection" (ICIS 2024)
AI assistant(s) used (name and version, e.g., “ChatGPT (GPT-5), Claude (Sonnet 5)”): Claude Code (Claude Opus 5.5, model id claude-opus-5-5)
How to use this log
AI use in this project is required, not banned. Every AI output your team relies on (a claim you repeat, a citation you include, code you commit, an idea
you adopt) must appear here as one row, whether or not it turned out to be correct. You do not need to log throwaway drafts or outputs you discarded
without using.
One log per team, kept in the root of your GitHub repository and updated as you work, not reconstructed at the end. Commit history should show it
growing over the semester. The completeness and honesty of this log is graded under Project Code; catching an AI error earns credit, hiding one costs it.

| Code | Category |
|------|----------|
| FC | Fabricated citation (paper, author, or venue that does not exist or does not say what was claimed) |
| NA | Nonexistent API or function (library, method, flag, or parameter that does not exist) |
| MR | Misstated result (real source, but the number, finding, or claim is wrong) |
| CW | Code runs but is wrong (executes without error, output is incorrect) |
| OC | Overclaim (true in a narrow case, stated as general) |
| OK | Verified correct (the output survived verification) |


Log
Role is one of: Reviewer, Archaeologist, Student Researcher, Reproducibility Checker, Quanta Correspondent. Add rows as needed.

| # | Date | Role | What the AI claimed or produced (short quote or summary) | Category | Verified? (yes / no / partially) | How you checked it (source, test, experiment) | Team member |
|---|------|------|-----------------------------------------------------------|----------|----------------------------------|-----------------------------------------------|-------------|
| 1 | 2026-11-21 | Reproducibility Checker | Paper CNN has 82,643 params (19-class); 89% of them (73,856) are in the Flatten→Dense(128) layer | OK | yes | `count_params()` in TensorFlow 2.21; real runs logged 80,450 / 80,966 / 82,643 for 2 / 6 / 19 classes | Samantha Hanna |
| 2 | 2026-11-21 | Reproducibility Checker | Small CNN (16/32 filters, BatchNorm, Dense(32)) has 11,651 params, about 7× smaller than the paper CNN | OK | yes | `count_params()`; run_summary.csv shows 11,090 / 11,222 / 11,651 params and 43–46 KB of weights | Samantha Hanna |
| 3 | 2026-11-21 | Student Researcher | Shrinking the conv widths and dense layer cuts size "while keeping highest accuracy" | OC | partially | The size cut is real. 45-run grid: on good seeds the small CNN nearly matches the paper CNN (19-class 0.982 vs 0.986), but some seeds failed (6-class seed 2 = 0.741) | Samantha Hanna |
| 4 | 2026-11-21 | Student Researcher | BatchNorm before ReLU "is folded into the conv weights in TFLite… costs nothing on the device" and helps the small model train | OC | no | Never converted to TFLite; the no-BatchNorm variant was never run. README now says "not measured" | Samantha Hanna |
| 5 | 2026-11-21 | Student Researcher | int8 post-training quantization "typically < 0.5 pp" accuracy loss, 4× smaller | OC | no | Never tested; the AI itself flagged it as unverified. Not used in results | Samantha Hanna |
| 6 | 2026-11-21 | Student Researcher | Keep Flatten instead of GlobalAveragePooling, because each input position is a feature, not a time step; GAP would be about 2–3K params | OC | no | Ablation never run. Our arithmetic gives about 3.5K params for GAP, so the estimate is low | Samantha Hanna |
| 7 | 2026-11-21 | Reviewer | The original comment in new_model.py was wrong ("fewer filters capture more features", a Conv1D layer "added") | OK | yes | Read the comment against the code; the comment was replaced | Samantha Hanna |
| 8 | 2026-11-21 | Reproducibility Checker | Timing method: `perf_counter`, warm-up, median of repeats, single-sample latency, RF single-thread timing | OK | yes | Implemented in src/benchmark.py and ran in all 45 runs; 0 timing-vs-evaluation disagreements | Samantha Hanna |
| 9 | 2026-11-21 | Reviewer | Imported pcaps are "7 Ethernet profiling + 10 Bluetooth" files and can't be used; download the CSVs instead | MR | partially | `file` confirmed the link types, but there were 12 Bluetooth files, not 10. The CSV advice was correct (51 train / 21 test downloaded) | Samantha Hanna |
| 10 | 2026-11-21 | Reproducibility Checker | scripts/download_train_data.py (Token cookie, resumable downloads, expected-file check); cookie lasts about 24 h | OK | yes | Error paths tested against the live site; `Max-Age=86400` header; 51/51 train and 21/21 test files verified with headers and no truncation | Samantha Hanna |
| 11 | 2026-11-21 | Reproducibility Checker | "No cookie given" means `CIC_TOKEN` isn't set in the new terminal; fixed the misleading "51 missing" message for test files | OK | yes | Re-ran with the token set; the corrected check listed exactly the 3 missing test files | Samantha Hanna |
| 12 | 2026-11-21 | Reproducibility Checker | .gitignore excludes the dataset, saved models, venv and secrets | OC | partially | Checked with `git status`. On 2026-11-26 the AI found `results/run_log.txt` (201 MB, over GitHub's 100 MB limit) was not ignored, and added it | Samantha Hanna |
| 13 | 2026-11-21 | Reproducibility Checker | src/original_model.py is an exact copy of the paper's model.py | OK | yes | `diff` against the paper's src/model.py: identical apart from line endings | Samantha Hanna |
| 14 | 2026-11-21 | Reproducibility Checker | src/benchmark.py plus the data_loader.py change: per-attack-type timing and CSV output | OK | yes | Tested on a 300-row-per-file mini dataset with a stub model of known accuracy (90%); the two bugs found were in the test harness, not the project code | Samantha Hanna |
| 15 | 2026-11-21 | Reviewer | rf_model.py docstring: sklearn defaults are "the usual RF baseline in CICIoMT2024 work" | OC | yes | The Dadkhah preprint states no RF settings; the AI retracted the phrase the same day | Samantha Hanna |
| 16 | 2026-11-21 | Reproducibility Checker | src/rf_model.py and `--model rf`: Random Forest on the same pipeline as the CNNs | OK | yes | End-to-end mini run; 45-run grid completed | Samantha Hanna |
| 17 | 2026-11-21 | Reproducibility Checker | Runtime estimates: small CNN ~36 min, paper CNN ~39 min, RF training 2.5–3 min, 36 runs ≈ 13–14 h, about 13 GB of RF models | OC | yes | Actual (run_log.txt): CNN runs ~25–33 min, RF training 68–109 s, grid ≈ 9.6 h, models 6.3 GB total. All overestimated | Samantha Hanna |
| 18 | 2026-11-21 | Reproducibility Checker | Small CNN batch inference "about 40% faster" than the paper CNN | MR | yes | run_summary.csv: 0.70 vs 1.37 µs per row, about 2× faster | Samantha Hanna |
| 19 | 2026-11-21 | Reproducibility Checker | Random Forest is "about 20,000× larger" than the small CNN | MR | yes | Compared the RF file size with the CNN's raw weight size. File-to-file it is about 3,800× (19-class) | Samantha Hanna |
| 20 | 2026-11-21 | Reproducibility Checker | src/run_all.py: runs the whole grid, skips finished runs, keeps going after failures | OK | yes | Mini-data test; ran the real 36-run grid and the 9 medium runs; dry-run reported "45 planned, 36 done, 9 to run" | Samantha Hanna |
| 21 | 2026-11-21 | Reviewer | Our data matches the paper's: its confusion matrices (Figs 2–4) row-sum exactly to our 1,614,182 test rows | OK | yes | Script summing the paper's figure values against our test-file counts: match for all three tasks | Samantha Hanna |
| 22 | 2026-11-21 | Archaeologist | The 80/20 split with random_state=42 comes from the paper's released code, not the PDF; the test set is the separate test files | OK | yes | Read the paper's data_loader.py; confusion-matrix row sums confirm the separate test set | Samantha Hanna |
| 23 | 2026-11-21 | Reviewer | The paper's CNN rows in Table 1 use weighted averages | OK | yes | Recomputed weighted metrics from Fig 4; weighted recall equals accuracy | Samantha Hanna |
| 24 | 2026-11-21 | Reviewer | Table 1's baseline rows (LR, AdaBoost, DNN, RF) were "copied" from reference [15] | OC | partially | Citation confirmed in the paper. The numbers don't match the [15] preprint; the journal version (IoT vol. 28, 101351) wasn't checked | Samantha Hanna |
| 25 | 2026-11-21 | Reviewer | From the paper's own figures: macro F1 0.959 / 0.885 / 0.710; 19-class recall is near 0 for Ping_Sweep, VulScan and OS_Scan | OK | yes | Computed from Figs 2–4; our reproduction shows the same pattern (OS_Scan 0.02, VulScan 0.00) | Samantha Hanna |
| 26 | 2026-11-21 | Reviewer | Errors in the paper's text: "100%" binary accuracy (actually 99.62%), the 6-class task described as "five types of DDoS and DoS", data called "time-series" | OK | yes | PDF text compared with the paper's own confusion matrices | Samantha Hanna |
| 27 | 2026-11-21 | Student Researcher | "A follow-up study reports RF ≈ 99.85%" | OC | partially | The AI marked it unverified at the time. A teammate later added Doménech et al. (2025) to Similar Works; their summary says it reports 99.85% RF accuracy. The AI never linked the claim to that paper | Samantha Hanna |
| 28 | 2026-11-21 | Student Researcher | Dadkhah preprint [15] doesn't state RF library or hyperparameters; lists "hyperparameter optimization" as future work | OK | yes | Searched the preprint PDF text | Samantha Hanna |
| 29 | 2026-11-21 | Student Researcher | The preprint's RF results are macro-averaged | OK | yes | Recomputed from its Tables 9–10; matched Table 8 to 8 decimal places (2- and 6-class) | Samantha Hanna |
| 30 | 2026-11-21 | Reviewer | The CNN paper's RF numbers don't match the preprint (paper 0.733 vs preprint 0.9955 accuracy, 19-class); the preprint's text also swaps RF and DNN | OK | yes | Compared the paper's Table 1 with the preprint's Table 8 and text. Our RF (0.9955) agrees with the preprint | Samantha Hanna |
| 31 | 2026-11-21 | Reviewer | Preprint 6-class labelling bug: 8,505 MQTT-DoS-Publish_Flood rows counted under DoS | OK | yes | Our test counts: MQTT-DoS-Publish_Flood has exactly 8,505 rows. The cause is inferred | Samantha Hanna |
| 32 | 2026-11-21 | Student Researcher | "Dadkhah et al. trained on all training rows" | OC | no | The preprint doesn't say. The AI hedged to "presumably", but table1_comparison.md still says "trains on the same rows" | Samantha Hanna |
| 33 | 2026-11-21 | Reproducibility Checker | `rf` trains on the CNNs' 80% split; `rf_full` on 100%; they "will probably score very similarly" | OK | yes | n_train_rows 5,728,664 vs 7,160,831; 19-class accuracy 0.9955 vs 0.9954 | Samantha Hanna |
| 34 | 2026-11-21 | Reviewer | The validation split is "nearly a copy of training… scores close to 100% for any model" | OC | yes | Failed seeds show validation tracking test, not training (small 6-class seed 2: train 0.988, val 0.719, test 0.741) | Samantha Hanna |
| 35 | 2026-11-21 | Archaeologist | The paper's text mentions early stopping but its code has none; its requirements aren't pinned | OK | yes | Read the paper's released code and requirements file | Samantha Hanna |
| 36 | 2026-11-21 | Reproducibility Checker | Paper-identical evaluation in main.py (`model.evaluate`/`predict`), both averaging methods reported | OK | yes | All 45 runs show 0 disagreements with the timing pass; our paper-CNN reproduction matches its published numbers | Samantha Hanna |
| 37 | 2026-11-21 | Reproducibility Checker | src/make_charts.py: paper-style confusion matrices, Table 1 replica, size, speed and recall charts | OK | yes | Ran on all runs; inspected each PNG and fixed two layout bugs (title and label overlap) | Samantha Hanna |
| 38 | 2026-11-21 | Reviewer | Small CNN 6-class seed 2 failed (0.741), with about 405,000 DDoS rows predicted as DoS, because of an "unlucky last epoch" | OC | partially | The confusion CSV confirms 404,725 DDoS→DoS. The cause (last epoch, no early stopping) was never tested | Samantha Hanna |
| 39 | 2026-11-23 | Reproducibility Checker | A .keras file is about 3× the weights because it also stores Adam's optimizer state | OC | partially | The numbers fit (979 KB file vs 314 KB weights), but it wasn't tested by saving without the optimizer | Samantha Hanna |
| 40 | 2026-11-23 | Reproducibility Checker | Medium CNN (24/48 filters, Dense(64)) has 32,763 params, about 2.5× smaller than the paper CNN; 9 runs take about 4–4.5 h | OK | partially | Param counts confirmed (31,658 / 31,918 / 32,763). Runs actually took about 7 h 44 m | Samantha Hanna |
| 41 | 2026-11-23 | Reproducibility Checker | Chart colours were validated as colour-blind safe | OK | yes | validate_palette.js rejected three orderings; the final order passed every check | Samantha Hanna |
| 42 | 2026-11-26 | Reproducibility Checker | Repo advice: ignore run_log.txt, pin library versions, delete the duplicate src/model.py | OK | partially | Checked with `git add --dry-run` (7.8 MB) and `pip freeze`. Version pinning and the deletion were not done yet | Samantha Hanna |
| 43 | 2026-11-26 | Reviewer | README advice: "Random Forest is 700× or more the small CNN's size" | MR | yes | 2-class: 68 MB / 0.18 MB ≈ 390×. 700× or more is only true for 6- and 19-class | Samantha Hanna |
| 44 | 2026-11-26 | Reviewer | README advice: "paper CNN reproduces within about 0.4 points of its published numbers" | OC | yes | run_summary.csv: within about 0.15 points, so the claim was conservative but imprecise | Samantha Hanna |
| 45 | 2026-11-29 | Reviewer | README Results numbers: false alarms 2,488 vs 3,445 (paper Fig 2: 2,834); ~3,100 Benign→Spoofing; ~8,000 vs ~1,350 DDoS/DoS errors; CNNs ≤5% recall on OS_Scan and VulScan; RF 31–84% on rare classes | OK | yes | Checked against results/confusion/*.csv and per_class_metrics.csv | Samantha Hanna |
| 46 | 2026-11-29 | Reviewer | README Small CNNs and Setup sections: architecture table, parameter counts, sizes, dataset sizes, hardware | OK | yes | Matched against run_summary.csv and the code | Samantha Hanna |
| 47 | 2026-11-29 | Reproducibility Checker | Git instruction `git pull --no-edit origin main` to merge a teammate's README edits | OC | yes | Only works when a pull strategy is already configured. It failed with "Need to specify how to reconcile divergent branches"; corrected to `git pull --no-rebase --no-edit`, which worked (merge commit 2aa74f8) | Samantha Hanna |
| 48 | 2026-11-28 | Archaeologist | It suggested a contemporary research article that was closely related to the original paper of our project | OK | yes | Read the paper's released code and requirements file | Roberto Perales |
| 49 | 2026-11-28 | Archaeologist | It claimed that the article specifically cited our original project research paper | OK | yes | Checked reference (40) on page 18 of the paper | Roberto Perales |
| 50 | 2026-11-28 | Archaeologist | It explained that a weighted performance metrics can mislead when certain attack types are more common than others | OK | yes | Reviewed section 2.2 on page 3 | Roberto Perales |
| 51 | 2026-11-28 | Archaeologist | It claimed that models trained on general IoT data performed worse than when tested on medical IoT data | OK | Yes | Reviewed the abstract and experimental results | Roberto Perales |
| 52 | 2026-11-28 | Archaeologist | It reported that Random Forest was able to get 99.85% accuracy and a 97% F1-score | OK | Yes | Checked Table 8 on page 14 and it was right | Robert Perales |
| 53 | 2026-11-28 | Archaeologist | It identified improvements involving dataset organization, balancing, and training strategies | OK | yes | Reviewed Sections 5.1 and 5.2 on pages 12–14 and it was right | Roberto Perales |
| 54 | 2026-11-28 | Student Researcher | Brainstorm ideas for future work section of README taking into account findings | ok | yes | Cross referenced recommendations with results of project and article to ensure that feasibility | Edgar Cavazos |
| 55 |11/25/26 |Reliability article| The article I took is credible and reliable peer reviewed | OK | Yes | Checked ISSN and Index/authors | Josh P. |
| 56 | 11/27/26|| The article I took is credible and reliable peer reviewed | OK | Yes | Checked ISSN and Index/authors | Josh P. |
| 57 | 11/28/26|Condensed Article source | Yes | Ai produced a shorter summary for me to cover the important details. |OK | Yes | Read entire paper, looked into their diagrams, replaced some sentences for details the AI included I found not worth |Josh P.|
| 58 |11/29/26 |Reviewing grammar for retyped summaries | Corrected grammar | OK | Yes | Read sources and read the summary | Josh P. |
| 59 |11/29/26 | Audited entire github Zip file | Told me what was missing and what needed to be finished | Coding, project completion | Yes | Ran the programs and UI | Josh P. |
| 60 |11/25/26 | | | | | | |
