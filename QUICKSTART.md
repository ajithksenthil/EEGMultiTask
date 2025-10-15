# Quick Start Guide - EEGMamba for EEG Foundation Challenge

This guide will get you up and running quickly with the EEGMamba implementation for the NeurIPS 2025 EEG Foundation Challenge.

## 🎯 Overview

We've adapted **EEGMamba** (a state-of-the-art EEG foundation model) for:
- **Challenge 1:** Response Time prediction in Contrast Change Detection task
- **Challenge 2:** P-factor (psychopathology) prediction from EEG

## 📦 Installation (5 minutes)

```bash
# 1. Install PyTorch (choose your CUDA version)
pip install torch torchvision torchaudio

# 2. Install Mamba
pip install mamba-ssm

# 3. Install competition dependencies
pip install braindecode eegdash mne pandas scikit-learn

# 4. Install other requirements
cd EEGMamba
pip install -r requirements.txt
```

## 📊 Download Data

Get the HBN-EEG dataset from: https://eeg2025.github.io/data/

```bash
# Place data in this structure:
EEGMultiTask/
├── data/
│   ├── R1_mini_L100_bdf/  (for quick testing)
│   ├── R5/                (main dataset)
│   └── ...
```

## 🚀 Training

### Option 1: Quick Test (mini dataset, ~30 minutes)

```bash
cd EEGMamba

# Challenge 1
python train_challenge1.py \
    --data_dir ../data \
    --release R5 \
    --mini True \
    --batch_size 32 \
    --epochs 10 \
    --n_layer 6

# Challenge 2
python train_challenge2.py \
    --data_dir ../data \
    --releases R5 \
    --mini True \
    --batch_size 32 \
    --epochs 5 \
    --n_layer 6
```

### Option 2: Full Training (several hours)

```bash
# Challenge 1 - Full model on full dataset
python train_challenge1.py \
    --data_dir ../data \
    --release R5 \
    --mini False \
    --batch_size 128 \
    --epochs 100 \
    --n_layer 12 \
    --lr 1e-3 \
    --use_pretrained True \
    --pretrained_path pretrained_weights/pretrained_EEGMamba.pth \
    --cuda 0

# Challenge 2 - Full model on full dataset
python train_challenge2.py \
    --data_dir ../data \
    --releases R5 R6 R7 \
    --mini False \
    --batch_size 128 \
    --epochs 50 \
    --n_layer 12 \
    --lr 2e-3 \
    --use_pretrained True \
    --pretrained_path pretrained_weights/pretrained_EEGMamba.pth \
    --cuda 0
```

## 📤 Create Submission

```bash
# 1. Test submission locally
python submission.py

# 2. Prepare submission zip
python prepare_submission.py

# 3. Upload submission-to-upload.zip to competition platform
```

## 🔍 What Was Created

### New Files:
```
EEGMamba/
├── models/
│   ├── eegmamba_hbn.py              # 129-channel EEGMamba
│   ├── model_for_challenge1.py      # RT prediction model
│   └── model_for_challenge2.py      # P-factor prediction model
├── datasets/
│   └── hbn_dataset.py               # HBN data loader
├── preprocessing/
│   └── preprocessing_hbn.py         # Preprocessing pipeline
├── train_challenge1.py              # Training script C1
└── train_challenge2.py              # Training script C2

Root directory:
├── submission.py                    # Competition submission
├── prepare_submission.py            # Zip creator
└── README_COMPETITION.md            # Full documentation
```

## 📈 Expected Performance

**Challenge 1 (Response Time):**
- Input: (batch, 129, 200) EEG
- Output: (batch, 1) response time
- Metric: RMSE
- Baseline: ~0.3-0.5s RMSE (EEGNeX)
- Target: <0.3s RMSE with EEGMamba

**Challenge 2 (P-Factor):**
- Input: (batch, 129, 200) EEG
- Output: (batch, 1) p-factor score
- Metric: MAE
- Baseline: ~0.5-0.8 MAE (EEGNeX)
- Target: <0.5 MAE with EEGMamba

## 🐛 Troubleshooting

### "No module named 'mamba_ssm'"
```bash
pip install mamba-ssm
```

### "CUDA out of memory"
Reduce batch size:
```bash
python train_challenge1.py --batch_size 32  # or 16
```

### "FileNotFoundError: data not found"
Check data directory structure:
```bash
ls -R data/
```

### Slow training
- Use GPU: `--cuda 0`
- Increase workers: `--num_workers 8`
- Use mini dataset for testing: `--mini True`

## 🎓 Key Architecture Changes

1. **Channel Adaptation:** 22 → 129 channels
2. **Task Change:** Classification → Regression
3. **Input Format:** (B,C,S,P) → (B,C,T) where T=200
4. **Loss Functions:**
   - Challenge 1: MSE (L2)
   - Challenge 2: MAE (L1)

## 📚 Resources

- Competition: https://eeg2025.github.io
- EEGMamba Paper: https://www.sciencedirect.com/science/article/pii/S0893608025006963
- Braindecode: https://braindecode.org
- EEGDash: https://eeglab.org/EEGDash

## 🤝 Support

Issues with:
- **Competition:** https://github.com/eeg2025/startkit/issues
- **EEGMamba:** https://github.com/wjq-learning/EEGMamba/issues
- **This implementation:** Open an issue in your repository

## ⏱️ Time Estimates

| Task | Time |
|------|------|
| Installation | 5 min |
| Download mini dataset | 5 min |
| Quick test (both challenges) | 30 min |
| Full training Challenge 1 | 2-4 hours |
| Full training Challenge 2 | 1-3 hours |
| Create submission | 2 min |

**Total for competition-ready submission:** ~6-8 hours

Good luck! 🚀
