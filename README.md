# CS4371-Group4

## How to Clone the Repo
<!-- TODO: git clone command, set up the virtual environment, install requirements, download the data, run the experiments -->

## Overview
<!-- TODO: what the project is, which paper it builds on, and why model size and speed matter for medical IoT devices -->

## Similar Works
<!-- TODO: add 2 related sources -->

## Small CNNs

We built two smaller versions of the paper's CNN. Both keep the paper's overall design (two convolution blocks followed by two dense layers) but use fewer filters and units.

| Layer | Paper CNN | Medium CNN (ours) | Small CNN (ours) |
|---|---|---|---|
| Input | 45 features | 45 features | 45 features |
| Conv block 1 | Conv1D(32, k=3) → ReLU | Conv1D(24, k=3) → BatchNorm → ReLU | Conv1D(16, k=3) → BatchNorm → ReLU |
| Pooling | MaxPool(2) | MaxPool(2) | MaxPool(2) |
| Conv block 2 | Conv1D(64, k=3) → ReLU | Conv1D(48, k=3) → BatchNorm → ReLU | Conv1D(32, k=3) → BatchNorm → ReLU |
| Pooling | MaxPool(2) | MaxPool(2) | MaxPool(2) |
| Flatten | 576 values | 432 values | 288 values |
| Hidden dense layer | Dense(128) | Dense(64) | Dense(32) |
| Output | Dense(classes), softmax | Dense(classes), softmax | Dense(classes), softmax |
| **Parameters (19-class)** | **82,643** | **32,763** | **11,651** |
| Compared with paper CNN | – | 2.5× smaller | 7× smaller |
| Saved model size | 0.98 MB | 0.42 MB | 0.18 MB |

**Why we shrank it this way**
- About 89% of the paper CNN's parameters sit in one layer: the connection from Flatten to Dense(128).
- That layer's size is (flatten size × dense units), so shrinking the last conv layer *and* the dense layer cuts it multiplicatively.
- We added BatchNorm to help the narrower networks train within the same 10 epochs. BatchNorm can be folded into the conv layer when the model is converted for deployment, so it should add almost nothing to the deployed size. We have not measured this yet.
- The medium CNN tests whether a model halfway in between does better than the small one.

## Experiment Setup + Goals

**Goals**
1. Reproduce the paper's CNN results to confirm our setup matches theirs.
2. Find out whether a much smaller CNN can keep the same accuracy.
3. Compare the CNNs with a Random Forest on accuracy, model size and speed.
4. Decide which model best suits a medical IoT device with limited memory and compute.

**Setup.** We copied the paper's code and settings so our results can be compared directly with its results.

| | |
|---|---|
| Dataset | CICIoMT2024 Wi-Fi and MQTT traffic (CSV files with 45 features per network flow) |
| Training data | 7,160,831 rows, split 80/20 into training (5,728,664) and validation (1,432,167) |
| Test data | 1,614,182 rows from separate capture files, never used in training |
| Tasks | 2-class (benign vs attack), 6-class (attack category), 19-class (specific attack) |
| CNN training | Adam optimizer, batch size 32, 10 epochs, same as the paper |
| Random Forest | scikit-learn defaults (100 trees, unlimited depth). One version trains on the same 80% as the CNNs; one trains on 100% of the training data |
| Repeats | 3 seeds per model and task (45 runs in total) |
| Hardware | Apple Silicon Mac, CPU only (10 cores, 32 GB RAM) |

**What we measured**
- **Accuracy:** accuracy, precision, recall and F1 (weighted, like the paper), macro F1, and recall for each class
- **Size:** number of parameters (CNNs), number of tree nodes (Random Forest), saved file size
- **Speed:** training time, batch inference time per row, time to classify a single flow, and time per attack type

## Results

All of our numbers come from the 1,614,182-row CICIoMT2024 test set and are averaged over 3 seeds per model. The full table, including standard deviations and macro precision and recall, is in [results/figures/table1_comparison.md](results/figures/table1_comparison.md).

### Performance across classification tasks

Precision, recall and F1 are weighted averages, which is how the paper reports its CNN. Macro F1 gives every class equal weight, so it shows how well each model handles the rare attack types.

| Model | Task | Accuracy | Precision | Recall | F1 | Macro F1 |
|---|---|---|---|---|---|---|
| Paper CNN (as published) | 2 Class | 0.99 | 0.99 | 0.99 | 0.99 | – |
| | 6 Class | 0.99 | 0.99 | 0.99 | 0.99 | – |
| | 19 Class | 0.99 | 0.98 | 0.99 | 0.98 | – |
| Paper CNN (our reproduction) | 2 Class | 0.997 | 0.997 | 0.997 | 0.997 | 0.965 |
| | 6 Class | 0.994 | 0.995 | 0.994 | 0.994 | 0.870 |
| | 19 Class | 0.986 | 0.988 | 0.986 | 0.984 | 0.718 |
| Medium CNN (ours) | 2 Class | 0.996 | 0.996 | 0.996 | 0.996 | 0.956 |
| | 6 Class | 0.840 | 0.937 | 0.840 | 0.838 | 0.792 |
| | 19 Class | 0.931 | 0.952 | 0.931 | 0.932 | 0.707 |
| Small CNN (ours) | 2 Class | 0.996 | 0.996 | 0.996 | 0.996 | 0.958 |
| | 6 Class | 0.875 | 0.921 | 0.875 | 0.877 | 0.811 |
| | 19 Class | 0.974 | 0.974 | 0.974 | 0.972 | 0.698 |
| Random Forest (ours, 80% of training data) | 2 Class | 0.999 | 0.999 | 0.999 | 0.999 | 0.983 |
| | 6 Class | 0.999 | 0.999 | 0.999 | 0.999 | 0.953 |
| | 19 Class | 0.996 | 0.996 | 0.996 | 0.995 | 0.910 |
| Random Forest [15] (as quoted in the paper)† | 2 Class | 0.996 | 0.971 | 0.951 | 0.961 | – |
| | 6 Class | 0.735 | 0.735 | 0.713 | 0.676 | – |
| | 19 Class | 0.733 | 0.691 | 0.577 | 0.551 | – |

† The paper's Random Forest row is cited from [15] and uses macro averages, so compare it with our Macro F1 column. Our Random Forest trained on 100% of the training data scores almost the same as the 80% version (see the full table).

- **Reproduction works:** our run of the paper's CNN matches its published numbers, so our setup is valid.
- **Small CNN ≈ paper CNN on good runs:** 19-class 0.982 vs 0.986, with 7× fewer parameters.
- **But the smaller CNNs are unstable:** a few seeds failed (6-class: small 0.741, medium 0.540; 19-class: medium 0.830), which drags down their averages. The paper CNN never failed.
- **Bigger isn't better here:** the medium CNN did no better than the small one.
- **Random Forest is the most accurate:** 0.996 on 19-class, far above the 0.733 the paper quotes for it.
- **Accuracy hides rare classes:** CNN macro F1 is only about 0.70 on 19-class.

### Confusion matrices (compare with the paper's Figs 2–4)

Each pair shows our reproduction of the paper's CNN next to our small CNN, both from seed 1. Seed 1 is a successful run for both models. The failed seeds appear in the accuracy chart further down.

**Binary classification (paper Fig 2)**

| Paper CNN (our reproduction) | Small CNN (ours) |
|---|---|
| <img src="results/figures/confusion_original_c2_s1.png" width="400"> | <img src="results/figures/confusion_small_c2_s1.png" width="400"> |

- Both CNNs catch over 99.8% of attacks.
- False alarms (benign flagged as attack): paper CNN 2,488 and small CNN 3,445, out of 37,607 benign flows. The paper's Fig 2 shows 2,834.

**Six-class classification (paper Fig 3)**

| Paper CNN (our reproduction) | Small CNN (ours) |
|---|---|
| <img src="results/figures/confusion_original_c6_s1.png" width="400"> | <img src="results/figures/confusion_small_c6_s1.png" width="400"> |

- Same weak spots as the paper's Fig 3: Spoofing, Recon and MQTT flows get mistaken for Benign.
- Our models also flag about 3,100 Benign flows as Spoofing, which the paper's Fig 3 doesn't show.
- The small CNN mixes up DDoS and DoS more: about 8,000 errors, against about 1,350 for the paper CNN.

**19-class classification (paper Fig 4)**

| Paper CNN (our reproduction) | Small CNN (ours) |
|---|---|
| <img src="results/figures/confusion_original_c19_s1.png" width="400"> | <img src="results/figures/confusion_small_c19_s1.png" width="400"> |

- The large attack classes (DDoS and DoS) are almost all correct.
- Same failures as the paper's Fig 4:
  - Recon-OS_Scan → predicted as Recon-Port_Scan
  - MQTT-DDoS-Publish_Flood → predicted as MQTT-DoS-Publish_Flood
  - Recon-VulScan, Recon-Ping_Sweep and MQTT-Malformed_Data → mostly predicted as Benign

### Additional comparisons (not in the paper)

**Accuracy and macro F1 for each model and task.** Each dot is one seed; the dashed line marks the paper CNN's published result.

<img src="results/figures/fig_accuracy_f1.png" width="800">

- Low dots on the blue and green bars = the failed small and medium CNN seeds.
- The Random Forest leads on macro F1 for every task.

**Recall for each class, 19-class task**

<img src="results/figures/fig_per_class_recall_c19.png" width="800">

- Every CNN catches 5% or less of Recon-OS_Scan and Recon-VulScan.
- The Random Forest catches 31–84% of the rare classes. This is its real advantage over the CNNs.

**Model size and inference time**

<img src="results/figures/fig_model_size.png" width="600">

<img src="results/figures/fig_inference_time.png" width="800">

<img src="results/figures/fig_size_vs_accuracy.png" width="600">

| | Small CNN | Medium CNN | Paper CNN | Random Forest |
|---|---|---|---|---|
| Size on disk (19-class) | **0.18 MB** | 0.42 MB | 0.98 MB | 686 MB |
| One flow at a time | **~0.1 ms** | ~0.1 ms | ~0.1 ms | ~1.9 ms |
| Batch, per row (19-class) | **0.70 µs** | 1.09 µs | 1.37 µs | 1.07 µs |

- The Random Forest is about 3,800× the small CNN's size, and it grows with the number of classes (68 MB for 2-class, 686 MB for 19-class).
- The CNNs answer one flow about 18× faster, which matters for real-time detection on a device.
- **Trade-off:** the Random Forest is the most accurate but too big for a medical IoT device. The small CNN fits easily but misses rare attacks and needs a reliable training run.

## Conclusion
<!-- TODO: main findings on the accuracy, size and speed trade-offs -->

## Future Work
<!-- TODO: next steps to try -->
