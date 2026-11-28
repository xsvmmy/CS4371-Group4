# CS4371-Group4

## How to Clone the Repo
<!-- TODO: git clone command, set up the virtual environment, install requirements, download the data, run the experiments -->

## Overview
<!-- TODO: what the project is, which paper it builds on, and why model size and speed matter for medical IoT devices -->

## Similar Works
<!-- TODO: add 2 related sources -->
Source Ciation: A. Anand, S. Rani, D. Anand, H. M. Aljahdali, and D. Kerr, "An Efficient CNN-Based Deep Learning Model to Detect Malware Attacks (CNN-DMA) in 5G-IoT Healthcare Applications," *Sensors*, vol. 21, no. 19, Sept. 2021, Art. no. 6346, doi: 10.3390/s21196346.

Summary:  This paper(source above) addresses the vulnerability of sensitive patient data and connected medical devices in 5G-IoT healthcare architectures to malware attacks. The authors propose CNN-DMA, a lightweight 2-layer Convolutional Neural Network trained on the Malimg dataset (9,339 malware samples across 25 families) by converting raw malware binaries into 32 x 32 x 1 grayscale images. Evaluated on a Raspberry Pi 3, the model achieves 99% detection accuracy, outperforming competing deep learning and machine learning baselines. (this is early stage of AI given this is 2021 paper as well.) Converting executable malware binaries into 8-bit grayscale images allows a lightweight, 2-layer CNN to automatically extract spatial texture features and accurately classify malware families in resource-constrained 5G-IoT healthcare environments without relying on manual

## Small CNNs
<!-- TODO: architecture table comparing the paper CNN, medium CNN and small CNN (layers, parameters, size), and why we shrank it this way -->

## Experiment Setup + Goals
<!-- TODO: dataset, train/validation/test split, training settings, models compared, seeds, what we measured, and what we wanted to find out -->

## Results
<!-- TODO: Table 1 replica, confusion matrices next to the paper's, and the accuracy, per-class recall, model size and inference time charts -->

## Conclusion
<!-- TODO: main findings on the accuracy, size and speed trade-offs -->

## Future Work
<!-- TODO: next steps to try -->
