# CS4371-Group4
Intro: What was interesting, what we learned, how it applies to our class
this GitHub repository uses machine learning on the CICIoMT2024 dataset to detect cyberattacks on medical IoT devices.

Lecture 4 (Network Security): The models inspect network traffic layers to identify common attacks like port scans, spoofing, and traffic floods

Lecture 5 (Packet Filtering): Once the models flag a threat, firewalls like iptables can automatically block the malicious traffic, while encrypted connections protect dataset downloads and AI tool calls

Lecture 6 (Access Control): The web app and codebase apply basic security hygiene by protecting API keys, validating uploaded data files, and restricting file permissions

Lecture 7 (Confidentiality & Integrity): Healthcare data rules keep sensitive device logs from leaking  and stop untrusted traffic or unreviewed AI code from corrupting the models

Lecture 8 (Software & Memory Layout): Running the Python scripts loads compiled libraries into memory, making trusted, pinned dependencies essential to prevent malicious code from loading

Lecture 9 (Runtime Defenses): Built-in OS protections—such as memory randomization, non-executable memory, and sandboxing—protect the application while it processes raw, untrusted network data
## How to Clone the Repo

1.On this main page make sure you're on the <>Code tab

2.Copy the URL for the repository

3.Open Git Bash

4.Change the current directory to the location where you want to the cloned directory

5.Type git clone, and then paste the URL you copied earlier

  git clone https://github.com/xsvmmy/CS4371-Group4.git
  
6.Enter to create your local clone

7.Move into the cloned folder

  cd CS4371-Group4

8.Create a virtual environment (Python 3.11)

  python -m venv venv

9.Activate the virtual environment

  source venv/Scripts/activate   (Git Bash on Windows)
  source venv/bin/activate       (Mac/Linux)

10.Install the required packages

  pip install -r requirements.txt

Using Gitkraken UI - nice for commit history and branching

1.Copy the URL for the repository

2.Open gitkraken and click the folder icon on the upper left

3.Click on the Clone tab

4.Paste the repo URL and set the folder location

5.Clone the repo

## How to Run

**1. Set up Python (3.11) and install packages**
```bash
cd CS4371-Group4
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**2. Get the dataset.** The CICIoMT2024 CSVs are too large for GitHub. See [data/train/train.txt](data/train/train.txt) and [data/test/test.txt](data/test/test.txt) for which files to download and where to put them.

**3. Run the experiments** (from the `src/` folder)
```bash
cd src
python main.py --model small --class_config 19 --seed 1   # one run
python run_all.py                                         # all 45 runs (takes days)
python make_charts.py                                     # rebuild charts in results/figures/
```
`--model` can be `small`, `medium`, `original`, `rf` or `rf_full`; `--class_config` can be `2`, `6` or `19`.

**4. Run the UI** *(work in progress)*
```bash
streamlit run src/app.py        # from the repo root; opens http://localhost:8501
```
The results and charts work right after cloning. **Run Threat Detection** also needs a trained small CNN in `results/models/` (run `python main.py --model small --class_config 2 --seed 1` first) and the training CSVs in `data/train/`. Then upload one of the test CSVs.

## Overview
The authors of this paper utilized a convolutional neural network (CNN) to detect cyberattacks based on
the network traffic of various Internet of Medical Things (IoMT) devices. The model is trained and tested
on the CICIoMT2024 dataset, which contains network traffic from 40 medical devices. The proposed
CNN uses a simple structure, consisting of two convolutional layers with 32 and 64 filters respectively,
each followed by a max pooling layer, and a fully connected layer of 128 neurons before the output
layer. The model is evaluated on three tasks: binary classification of benign and attack traffic, classifying
the traffic as benign or one of the 5 attack categories, and identifying all 18 attack types and the benign
traffic. This paper highlights the highly accurate performance of the CNN compared to alternative
machine learning frameworks such as Logistic Regression, AdaBoost, Random Forest, and a deep neural
network. This improvement is shown in the F1-Score for the third evaluated task, where the CNN scores
a 0.98 whereas the models from the original dataset paper score 0.55 or below. However, the results of
the comparison models were taken from the original dataset study rather than being rerun by the
authors under the same conditions. Overall, these results showcase the CNN’s potential as a reliable
cyber defense for IoMT devices. In the Discussion section of the paper, the authors acknowledge the
“model's reliance on high-quality, up-to-date training data and the computational expense of CNNs”.
They suggest that model compression can make the model more practical for real-world, resourcelimited IoMT devices, and other forms of edge computing.



## Similar Works


Source Ciation: A. Anand, S. Rani, D. Anand, H. M. Aljahdali, and D. Kerr, "An Efficient CNN-Based Deep Learning Model to Detect Malware Attacks (CNN-DMA) in 5G-IoT Healthcare Applications," *Sensors*, vol. 21, no. 19, Sept. 2021, Art. no. 6346, doi: 10.3390/s21196346.

Josh's Article

Summary:  This paper(source above) addresses the vulnerability of sensitive patient data and connected medical devices in 5G-IoT healthcare architectures to malware attacks. The authors propose CNN-DMA, a lightweight 2-layer Convolutional Neural Network trained on the Malimg dataset (9,339 malware samples across 25 families) by converting raw malware binaries into 32 x 32 x 1 grayscale images. Evaluated on a Raspberry Pi 3, the model achieves 99% detection accuracy, outperforming competing deep learning and machine learning baselines. (this is early stage of AI given this is 2021 paper as well.) Converting executable malware binaries into 8-bit grayscale images allows a lightweight, 2-layer CNN to automatically extract spatial texture features and accurately classify malware families in resource-constrained 5G-IoT healthcare environments without relying on manual
<img width="1544" height="779" alt="image" src="https://github.com/user-attachments/assets/feaf3e2c-bd80-43c9-be8d-bb498c3083c4" />
Attacks are as listed: 

Signal insertion attacks

Signal splitting attacks

Spoofing attack

Single component attack

Distributed Denial of Service (DDoS)

SQL Injections

Cross-site scripting

Routing attacks

Message disclosure

Message modification

Eavesdropping

Replaying attack

Compromised node attack

Denial of service (DoS) attack

Other attacks:

Black and gray hole attack: A network is affected by putting an infected node that changes the entries in a routing table containing information of all of its neighboring nodes and the information is being sent to the compromised node. Both Blackhole and Gray hole attacks can be differentiated, as gray hole attacks reply with some data that is non critical to its neighboring nodes whereas black hole attacks do not reply.
Sybil attack: These attacks modify the entries in a routing table by using an infected sensor that impersonates multiple sensors.

Social engineering: This type of attack exploits the user in such a way that they share their personal information with the attacker which would benefit the attacker [50].

Traffic analysis: In this type of attack, intruders just want the information from the characteristics such as locations of both sender and receiver intruder observes and no manipulation of data takes place 

All the possible attacks on healthcare systems are being discussed above.



<img width="1145" height="650" alt="image" src="https://github.com/user-attachments/assets/d008517d-0834-40f4-a410-efadb861a15d" />


<img width="979" height="979" alt="image" src="https://github.com/user-attachments/assets/9920c4f7-ba80-4b99-affb-ce721771bc59" />


5G-IoT healthcare is an important field, and the security of sensitive information or personal records of the patient is of major importance. The deep neural network with CNN for maintaining security was proposed in this paper. The main focus of the parameters is on fully connected and pooling layers. To capture the different malware families of the image for the protection of sensitive data and information, an efficient method is used. The requirements for a model are to be fit for a fixed number of epochs 20, batch size of 64 samples, and exposure of 25 classes.


Roberto's article

(https://www.sciencedirect.com/science/article/pii/S2542660525001453?via%3Dihub)

Title: 
Evaluating and enhancing intrusion detection systems in IoMT: The importance of domain-specific datasets

Source Citation: 
J. Doménech, O. León, M. S. Siddiqui, and J. Pegueroles, "Evaluating and enhancing intrusion detection systems in IoMT: The importance of domain-specific datasets," Internet of Things, vol. 32, 2025, Art. no. 101631, doi: 10.1016/j.iot.2025.101631.

Summary of the article:
This research paper focuses on the importance of using a specific dataset that is designed for medical IoT devices when making intrusion detection systems. In the article, the researchers compared CICIoT2023 and CICIoMT2024 and they found that the models that were trained on the regular IoT data did a lot worse when tested on specifically medical IoT data. In the article, they also searched for ways to improve the medical data and said that they were using better data, organization, better balancing and training strategies. After they applied their improvements in planning their Random Forest model was able to get an accuracy of 99.85% and a F1-score of 97%.

Relation to our project: 
This article cites our original research paper in reference 40. Section 2.2 has the author discuss how weighted performance metrics can mislead when certain types of attacks are more common than others. This circles back to our project specifically since we also use the same CICIoMT2024 dataset and we found differences between the weighted and macro F1-scores of our models. These distinctions between this research and our project shows us why it’s crucial to consider how well a model is able to detect individual attack types rather than only looking at its overall accuracy since the accuracy can be misleading and useless if it doesn’t achieve its purpose at all with its accuracy.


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
This project evaluated the paper's 1D CNN on the CICIoMT2024 dataset against smaller CNN's and a Random Forest under identical conditions (45 runs across 3 seeds). Our reproduction matched the paper's published metrics, while shrinking the CNN by 7× (down to 0.18 MB) exposed a clear trade off between size, stability, and accuracy. On successful runs, our Small CNN nearly matched the baseline (0.982 vs. 0.986 accuracy on the 19-class task), but reduced capacity caused training instability, with failed seeds dragging down its averages. This issue notably did not get fixed with the greater capacity of the medium CNN.

We also found that high overall accuracy hides rare-class failures: every CNN caught 5% or less of Recon-OS_Scan and Recon-VulScan and frequently misclassified MQTT-Malformed_Data and Recon-Ping_Sweep as benign. Retraining Random Forest on the same data outperformed all CNNs (0.996 accuracy, 0.910 Macro F1, and 31–84% recall on rare attacks, above the 0.733 quoted in the paper), but at 686 MB (3,800× larger than the Small CNN) and ~1.9 ms per flow (~18× slower than the CNNs' ~0.1 ms), it is impractical for constrained medical devices. Ultimately, a 0.18 MB CNN classifying flows in ~0.1 ms (0.70 µs/row batched) offers promising evidence for lightweight edge intrusion detection and pinpoints the exact stability and rare-class bottlenecks for future work.

### What did not go well
- 4 of 18 small/medium CNN runs failed to train properly (down to 54% accuracy); the paper's CNN never did, and the larger medium CNN did not fix this.
- High overall accuracy hid rare-class failures (≤5% recall on Recon-OS_Scan and Recon-VulScan for every CNN).
- The validation split was near-identical to training data, so it could not catch failed runs.
- Timing was measured on a laptop CPU, not a real medical device, and planned compression (quantization, distillation) was not tested.
- The paper's comparison models were copied from another study; retraining a Random Forest ourselves gave much better results (0.91 vs 0.73 macro F1).

### Lessons learned
- Report macro F1 and per-class recall, not just accuracy, on imbalanced data.
- Run multiple seeds; a single run can make a model look much better or worse than it is.
- Shrinking a model is a trade-off between size, accuracy, and training stability.
- Compare models under the same conditions instead of trusting numbers from other papers.

## Future Work
Some future work could include knowledge distillation training where a more compact model learns to imitate the behavior of larger, more accurate "teacher" model rather than relying on hard labels. The compact model learns from soft targets/probabilities produced by the teacher model.

The Streamlit UI (`src/app.py`) is still a work in progress. Next steps are saving the preprocessing scaler with the trained model so detection works without the full training data, and letting users pick between the small, medium, paper CNN and Random Forest models.
