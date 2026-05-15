# Felidae Conservation Fund: SpeciesNet Evaluation Pipeline

This repository contains a complete pipeline for running, testing, and evaluating Google's open-source **SpeciesNet** machine learning model locally using camera trap data from the Felidae Conservation Fund.

## Overview
**SpeciesNet** is a generalized, zero-shot computer vision model developed by Google to automatically detect and classify wildlife in camera trap images. 

This project aims to rigorously stress-test SpeciesNet against the human-verified **Felidae Conservation Fund 2020-2025 Dataset** (hosted on LILA BC) to determine if the model is reliable enough to automate the sorting of local predators and large mammals.

## Prerequisites & Installation
SpeciesNet currently requires a Python version `< 3.13`. We highly recommend using Conda to isolate the environment.

```bash
# Create and activate a Conda environment with Python 3.12
conda create -n speciesnet_env python=3.12 -y
conda activate speciesnet_env

# Install required packages
pip install speciesnet pandas matplotlib seaborn scikit-learn
```

---

## Usage: The Evaluation Pipeline

### Step 1: Generate Ground Truth
To evaluate the model, you need the official human-verified labels from LILA BC.
1. Download the Felidae dataset metadata JSON from LILA BC.
2. Ensure your camera trap images are stored in a local directory (e.g., `./test_images`).
3. Run the generation script to parse the massive JSON file and create a simple target CSV for the specific images you downloaded.

```bash
python generate_ground_truth.py
```
*Outputs: `ground_truth.csv`*

### Step 2: Run Inference
Pass your folder of test images through the SpeciesNet ensemble model. The first time you run this, it will automatically download the PyTorch model weights.

```bash
python run_inference.py
```
*Outputs: `predictions.json`*

### Step 3: Evaluate Metrics
Run the evaluation script to compare the model's predictions against the human ground truth. 

*Note: This script automatically applies a translation dictionary to map SpeciesNet's specific taxonomic outputs (e.g., "northern raccoon") to LILA BC's human annotations ("raccoon").*

```bash
python evaluate_metrics.py
```
*Outputs:*
* Terminal classification report
* `classification_report.csv` (Spreadsheet of precision/recall metrics)
* `confusion_matrix_option_b.png` (Visual heatmap of the model's performance)

---

## Interpreting the Results

When sharing the `classification_report.csv` and confusion matrix with the broader team, it is important to understand how to read the metrics:

* **Precision:** When SpeciesNet guessed an animal (e.g., Puma), what percentage of the time was it actually correct?
* **Recall:** Out of all the true images of an animal in the dataset, what percentage did SpeciesNet successfully find?
* **Support:** The total number of images for that specific animal in the test dataset.

### The Big Wins (High Reliability)
The evaluation proves that SpeciesNet is highly reliable straight out of the box for the Felidae Fund's core monitoring targets. When the camera gets a clear shot of a target species, the model performs exceptionally well:
* **Puma:** 100% Precision
* **Bobcat:** 93% Precision
* **Coyote:** 89% Precision
* **Gray Fox:** 98% Precision
* **Raccoon & Striped Skunk:** 93% - 98% Precision
* **Virginia Opossum:** 100% Precision

### Understanding the Overall Accuracy (48%)
At first glance, an overall accuracy of 48% might seem low. However, this number does not mean the model is failing; rather, it reflects the realities of camera trap data engineering. The drop in the unweighted average is caused by:

1. **The "Long Tail" Effect:** Trail cameras capture a massive variety of rare, small, or fast-moving animals (e.g., acorn woodpeckers, brush rabbits, various bird species). These animals are notoriously difficult to capture clearly, resulting in low model scores (0-10%) that drag the *average* accuracy down. 
2. **Taxonomic Granularity:** Human annotators often label blurry photos with broad buckets (e.g., "unknown bird", "mouse or rat"). SpeciesNet, however, forces a highly specific prediction (e.g., "deer mouse"). Even if the model correctly identified the specific animal, it fails the strict text-matching evaluation against the vague human label.

**The Solution Used in this Pipeline:** To get a true representation of the model's capabilities, our `evaluate_metrics.py` script utilizes an **"Option B" filtering method**. It strips out the vague "unknown" and "family/order" human labels, forcing the evaluation to only score the model on images where the human annotators were 100% confident in the specific animal they saw. 

When you account for how common the core animals actually are in the dataset (the *Weighted Average*), the model's real-world reliability sits at a much higher **66%**, with near-perfect identification of priority predators.
