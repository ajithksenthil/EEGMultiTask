# EEGMamba for EEG Foundation Challenge (NeurIPS 2025)

This repository contains the implementation of **EEGMamba** adapted for the EEG Foundation Challenge at NeurIPS 2025.

## 🎯 Challenges

### Challenge 1: Cross-Task Transfer Learning
**Goal:** Predict response time in Contrast Change Detection task using knowledge from passive EEG tasks.

- **Input:** EEG data (129 channels, 200 timepoints, 100 Hz)
- **Output:** Response time (continuous value in seconds)
- **Metric:** RMSE (Root Mean Squared Error)

### Challenge 2: Externalizing Prediction
**Goal:** Predict externalizing behavior from EEG recordings.

- **Input:** EEG data (129 channels, 200 timepoints, 100 Hz)
- **Output:** Externalizing score (continuous value)
- **Metric:** Normalized RMSE (NRMSE)

## 🏗️ Architecture

Our solution adapts **EEGMamba**, a state-of-the-art EEG foundation model based on Mamba state space models, to handle:

1. **129 channels** (instead of typical 19-22 channels)
2. **Regression tasks** (instead of classification)
3. **HBN-EEG dataset format** (BIDS-formatted BDF files)

### Key Components

- **EEGMambaHBN**: Modified backbone for 129-channel EEG
- **PatchEmbeddingHBN**: Adapted patch embedding with time + spectral features
- **EEGMambaForRegression**: Regression head on top of EEGMamba features
- **Challenge-specific models**: Optimized for RT and externalizing prediction

## 📁 Repository Structure

```
EEGMultiTask/
├── EEGMamba/
│   ├── models/
│   │   ├── eegmamba.py                    # Original EEGMamba
│   │   ├── eegmamba_hbn.py               # Adapted for 129 channels
│   │   ├── model_for_challenge1.py       # Challenge 1 model (RT prediction)
│   │   └── model_for_challenge2.py       # Challenge 2 model (Externalizing prediction)
│   ├── datasets/
│   │   └── hbn_dataset.py                # HBN-EEG dataset loader
│   ├── preprocessing/
│   │   └── preprocessing_hbn.py          # Preprocessing pipeline
│   ├── train_challenge1.py               # Training script for Challenge 1
│   ├── train_challenge2.py               # Training script for Challenge 2
│   └── pretrained_weights/
│       └── pretrained_EEGMamba.pth       # Pretrained weights
├── R1_mini_L100_bdf/                      # HBN-EEG mini dataset
├── startkit/                              # Competition starter kit
└── submission.py                          # Submission file

```

## 🚀 Getting Started

### 1. Install Dependencies

```bash
# Install PyTorch (adjust for your CUDA version)
pip install torch torchvision torchaudio

# Install Mamba
pip install mamba-ssm

# Install competition dependencies
pip install braindecode eegdash mne

# Install other requirements
pip install -r EEGMamba/requirements.txt
```

### 2. Download Data

Download the HBN-EEG dataset from the [competition website](https://eeg2025.github.io/data/).

```bash
# Place data in the following structure:
data/
├── R1_mini_L100_bdf/
├── R5/
└── ...
```

### 3. Train Models

#### Challenge 1: Response Time Prediction

```bash
cd EEGMamba

python train_challenge1.py \
    --data_dir ../data \
    --release R5 \
    --mini True \
    --batch_size 128 \
    --epochs 100 \
    --lr 1e-3 \
    --n_layer 12 \
    --use_pretrained True \
    --pretrained_path pretrained_weights/pretrained_EEGMamba.pth \
    --save_dir checkpoints/challenge1
```

#### Challenge 2: Externalizing Prediction

```bash
python train_challenge2.py \
    --data_dir ../data \
    --releases R5 \
    --mini True \
    --batch_size 128 \
    --epochs 50 \
    --lr 2e-3 \
    --n_layer 12 \
    --use_pretrained True \
    --pretrained_path pretrained_weights/pretrained_EEGMamba.pth \
    --save_dir checkpoints/challenge2
```

### 4. Prepare Submission

```bash
# Copy trained weights
cp EEGMamba/checkpoints/challenge1/weights_challenge_1.pt .
cp EEGMamba/checkpoints/challenge2/weights_challenge_2.pt .

# Test submission locally
python submission.py

# Create submission zip
python prepare_submission.py
```

The submission zip will contain:
- `submission.py`
- `weights_challenge_1.pt`
- `weights_challenge_2.pt`
- `models/` (EEGMamba code)

## 🔧 Key Modifications

### 1. Architecture Adaptations

**Original EEGMamba:**
- Input: `(batch, 22, 4, 200)` - 22 channels, 4 segments, 200 points/segment
- Task: Multi-class classification

**Modified EEGMamba for HBN:**
- Input: `(batch, 129, 200)` - 129 channels, 200 timepoints
- Task: Regression (RT or Externalizing)
- Changes:
  - Flexible channel handling in PatchEmbedding
  - Adaptive pooling + regression head
  - MSE loss functions for NRMSE metric

### 2. Preprocessing Pipeline

- Uses `eegdash` for BIDS dataset loading
- Compatible with competition evaluation format
- Handles event markers for Challenge 1
- Multi-task data loading for Challenge 2

### 3. Training Strategy

**Challenge 1:**
- Pre-train on passive tasks (optional)
- Fine-tune on Contrast Change Detection
- MSE loss, RMSE metric
- Early stopping on validation RMSE

**Challenge 2:**
- Train on all available tasks
- MSE loss (RMSE/NRMSE metric)
- Subject-level generalization
- Early stopping on validation RMSE

## 📊 Results

*(Add your results here after training)*

| Challenge | Metric | Train | Val | Test |
|-----------|--------|-------|-----|------|
| 1 (RT)    | NRMSE  | -     | -   | -    |
| 2 (Externalizing) | NRMSE | -     | -   | -    |

## 🎓 Citation

If you use this code, please cite:

```bibtex
@article{wang2025eegmamba,
  title={EEGMamba: An EEG foundation model with Mamba},
  author={Wang, Jiquan and Zhao, Sha and Luo, Zhiling and Zhou, Yangxuan and Li, Shijian and Pan, Gang},
  journal={Neural Networks},
  year={2025},
  publisher={Elsevier}
}
```

Competition citation:
```bibtex
@misc{eeg2025challenge,
  title={EEG Foundation Challenge},
  howpublished={\url{https://eeg2025.github.io}},
  year={2025}
}
```

## 📝 License

This project is based on EEGMamba and follows its license. The competition data follows the HBN-EEG dataset license (CC BY SA 4.0).

## 🤝 Acknowledgments

- Original EEGMamba authors
- EEG Foundation Challenge organizers
- HBN-EEG dataset contributors
- Braindecode and MNE communities
