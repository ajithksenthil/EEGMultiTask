# EEG Foundation Challenge - Submission Package

**Team:** [Your Team Name]
**Competition:** NeurIPS 2025 EEG Foundation Challenge
**Date:** October 2025

---

## 📦 Package Contents

```
submission/
├── README.md                       # This file
├── requirements.txt                # Python dependencies
├── models/
│   ├── weights_challenge_1.pt     # Trained model for Challenge 1
│   └── weights_challenge_2.pt     # Trained model for Challenge 2
├── code/
│   ├── predict_challenge1.py      # Inference script for Challenge 1
│   ├── predict_challenge2.py      # Inference script for Challenge 2
│   ├── preprocessing/
│   │   └── preprocessing_hbn.py   # Data preprocessing
│   └── models/
│       ├── model_for_challenge1.py
│       ├── model_for_challenge2.py
│       ├── eegmamba_hbn.py
│       └── modules/               # Mamba modules
└── documentation/
    ├── training_report.md         # Training process and results
    └── model_architecture.md      # Model details
```

---

## 🚀 Quick Start

### Installation

```bash
pip install -r requirements.txt
```

### Generate Predictions

**Challenge 1: Response Time Prediction**
```bash
python code/predict_challenge1.py \
    --model_path models/weights_challenge_1.pt \
    --data_dir /path/to/test/data \
    --output_file challenge1_predictions.csv
```

**Challenge 2: P-Factor Prediction**
```bash
python code/predict_challenge2.py \
    --model_path models/weights_challenge_2.pt \
    --data_dir /path/to/test/data \
    --output_file challenge2_predictions.csv
```

---

## 📊 Model Performance

### Challenge 1: Response Time Prediction

**Training Data:**
- Task: Contrast Change Detection (CCD)
- Releases: R1-R11 (mini versions)
- Total recordings: 657
- Total subjects: 219

**Performance:**
- Validation NRMSE: [To be filled after training]
- Test NRMSE: [To be filled after training]

### Challenge 2: P-Factor Prediction

**Training Data:**
- Tasks: Contrast Change Detection (CCD) + Symbol Search (SyS)
- Releases: R1-R11 (mini versions)
- Total recordings: 880
- Total subjects: 220

**Performance:**
- Validation NRMSE: [To be filled after training]
- Test NRMSE: [To be filled after training]

### Final Competition Score

**Formula:** 0.30 × C1_NRMSE + 0.70 × C2_NRMSE

**Final Score:** [To be filled after training]

---

## 🏗️ Model Architecture

### Base Model: EEGMamba

**Architecture:**
- **Type:** State-Space Model (Mamba) adapted for EEG
- **Input:** 129 channels × 200 time points (2 seconds at 100 Hz)
- **Layers:** 12 Mamba layers
- **Model dimension:** 200
- **Parameters:** ~2.15M

**Key Features:**
- Long-range temporal modeling with state-space models
- Efficient sequence processing (linear complexity)
- Channel-wise feature extraction
- Dropout: 0.3 for regularization

### Challenge 1 Head
- Task: Response time regression
- Output: Single continuous value (reaction time in seconds)
- Loss: MSE Loss
- Metric: Normalized RMSE (NRMSE)

### Challenge 2 Head
- Task: P-factor regression
- Output: Single continuous value (psychopathology score)
- Loss: MSE Loss
- Metric: Normalized RMSE (NRMSE)

---

## 🔧 Training Details

### Hyperparameters

**Challenge 1:**
```python
{
    "epochs": 100,
    "batch_size": 128,
    "learning_rate": 1e-3,
    "weight_decay": 1e-5,
    "optimizer": "AdamW",
    "scheduler": "CosineAnnealingLR",
    "early_stopping_patience": 25,
    "dropout": 0.3
}
```

**Challenge 2:**
```python
{
    "epochs": 50,
    "batch_size": 128,
    "learning_rate": 2e-3,
    "weight_decay": 1e-5,
    "optimizer": "AdamW",
    "scheduler": "CosineAnnealingLR",
    "early_stopping_patience": 25,
    "dropout": 0.3
}
```

### Data Preprocessing

1. **Loading:** EEGChallengeDataset via eegdash
2. **Filtering:** Remove problematic subjects (as per competition guidelines)
3. **Windowing:**
   - Challenge 1: Event-based windows (stimulus-locked, 2s)
   - Challenge 2: Fixed-length windows (4s window, 2s stride, 2s crops)
4. **Normalization:** Per-channel z-score normalization
5. **Splitting:** Subject-based train/val/test (70/15/15)

### Training Environment

- **Platform:** Google Colab
- **GPU:** Tesla T4 / V100
- **Training time:** ~24-36 hours total
- **Framework:** PyTorch 2.x
- **Random seed:** 2025

---

## 📋 Requirements

### Python Version
- Python 3.8+

### Core Dependencies
```
torch>=2.0.0
numpy>=1.21.0
pandas>=1.3.0
scikit-learn>=1.0.0
tqdm>=4.62.0
```

### EEG & Mamba Specific
```
mamba-ssm>=1.0.0
braindecode>=0.8.0
eegdash>=0.1.0
einops>=0.6.0
causal-conv1d>=1.0.0
```

See `requirements.txt` for complete list.

---

## 🎯 Inference Details

### Input Format

**Expected data structure:**
- EEG recordings in HBN format
- 129 channels
- 100 Hz sampling rate
- Properly formatted via EEGChallengeDataset

### Output Format

**CSV with columns:**
- `sample_index`: Index of the sample
- `prediction`: Model prediction
- `target`: Ground truth (if available)

### Hardware Requirements

**Minimum:**
- GPU with 8GB VRAM (for batch size 128)
- 16GB RAM

**Recommended:**
- GPU with 16GB+ VRAM
- 32GB RAM

---

## 📝 Training Strategy

### Phase 1: Multi-Release Mini Training (Current)

**Approach:**
- Use all available mini releases (R1-R11)
- Challenge 1: Train on CCD only
- Challenge 2: Train on CCD + SyS (multi-task)

**Rationale:**
- Mini releases contain limited tasks (CCD + SyS only)
- Passive tasks (RS, SuS, MW) not available
- Provides baseline performance with guaranteed data availability

### Phase 2: Full Release Enhancement (If Needed)

**Approach:**
- Download full releases to access passive tasks
- Challenge 1: Pretrain on passive → fine-tune on CCD
- Challenge 2: Train on all 6+ tasks (multi-task)

**Trigger:**
- Only if Phase 1 NRMSE > 0.80

---

## 🔬 Key Design Decisions

### 1. Multi-Release Training
**Why:** Maximize data utilization across all 11 releases
**Impact:** 657 CCD + 220 SyS recordings vs. ~60 from single release

### 2. Subject-Based Splitting
**Why:** Prevent data leakage between train/val/test
**Impact:** Tests generalization to new subjects (competition requirement)

### 3. NRMSE as Primary Metric
**Why:** Official competition metric (normalized by target std)
**Impact:** Model selection based on NRMSE, not raw loss

### 4. Early Stopping
**Why:** Prevent overfitting on limited data
**Impact:** Patience of 25 epochs, typically stops around epoch 50-70

### 5. EEGMamba Architecture
**Why:** State-space models excel at long-range temporal dependencies
**Impact:** Better than transformers for EEG sequence modeling

---

## 📊 Validation Strategy

**Data Split:**
- Train: 70% of subjects
- Validation: 15% of subjects
- Test: 15% of subjects

**Why subject-based?**
- Competition evaluates on new subjects
- Prevents data leakage
- Tests true generalization

**Seed:** 2025 (for reproducibility)

---

## ⚠️ Known Limitations

### Data Limitations
1. **Mini releases only:** No passive tasks (RS, SuS, MW)
2. **Limited tasks:** Only 2 tasks (CCD + SyS) vs. 6+ in full
3. **Sample size:** ~880 total recordings (moderate)

### Model Limitations
1. **No pretraining:** Challenge 1 trained directly on CCD
2. **Limited multi-task:** Only 2 tasks for Challenge 2
3. **Subject generalization:** Performance depends on subject similarity

### Potential Improvements (Phase 2)
1. Add passive task pretraining for Challenge 1
2. Include all 6+ tasks for Challenge 2
3. Use full releases for more data

---

## 📧 Contact

**Team:** [Your Team Name]
**Email:** [your.email@example.com]
**GitHub:** [repository link]

---

## 📜 License

[Specify license]

---

## 🙏 Acknowledgments

- NeurIPS 2025 EEG Foundation Challenge organizers
- HBN dataset creators
- EEGdash and Braindecode libraries
- Mamba-SSM authors

---

**Generated:** October 2025
**Version:** Phase 1 (Multi-Release Mini)
