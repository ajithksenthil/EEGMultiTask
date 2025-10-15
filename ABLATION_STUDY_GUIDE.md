# 🧪 Ablation Study Guide - Data Augmentation

**Purpose:** Test different augmentation strategies to find the best configuration
**Based on:** Algorithmic_Improvement.md research recommendations

---

## 🎯 What We're Testing

### Augmentation Levels

**1. Baseline (none)**
- No augmentation
- Pure model performance on original data
- **Use case:** Establish baseline NRMSE

**2. Light**
- Additive noise (σ=0.05)
- Scaling (0.9-1.1)
- **Use case:** Minimal augmentation, low risk

**3. Medium**
- Additive noise (σ=0.1)
- Scaling (0.8-1.2)
- Temporal shifting (±10 samples)
- **Use case:** Balanced augmentation

**4. Heavy**
- All of Medium +
- Time warping (0.9-1.1)
- Channel dropout (5%)
- **Use case:** Maximum augmentation

**5. Recommended**
- Noise (σ=0.1)
- Scaling (0.85-1.15)
- Temporal shift (±15 samples)
- Channel dropout (5%)
- **Use case:** Research-backed optimal config

---

## 🚀 How to Run

### Option 1: Full Ablation Study (Automatic)

**Test all 5 configurations:**
```bash
python run_ablation_study.py --challenge both
```

This will:
- Run 5 experiments for Challenge 1
- Run 5 experiments for Challenge 2
- Compare results
- Generate summary report

**Time:** ~24-48 hours for full study

### Option 2: Quick Test (10 epochs each)

**Fast validation:**
```bash
python run_ablation_study.py --challenge both --quick
```

**Time:** ~4-6 hours

### Option 3: Single Configuration (Manual)

**Baseline (no augmentation):**
```bash
python EEGMamba/train_challenge1_multi_release.py \
  --data_dir data \
  --mini True \
  --epochs 100 \
  --augmentation none \
  --experiment_name baseline \
  --save_dir checkpoints/c1_baseline
```

**With recommended augmentation:**
```bash
python EEGMamba/train_challenge1_multi_release.py \
  --data_dir data \
  --mini True \
  --epochs 100 \
  --augmentation recommended \
  --experiment_name recommended \
  --save_dir checkpoints/c1_recommended
```

**Available augmentation levels:**
- `none` - Baseline
- `light` - Minimal
- `medium` - Balanced
- `heavy` - Maximum
- `recommended` - Research-backed

---

## 📊 Expected Results

### Based on Research Literature

**Typical NRMSE improvements:**
- Light: -0.02 to -0.05 vs baseline
- Medium: -0.05 to -0.10 vs baseline
- Heavy: -0.05 to -0.15 vs baseline (may overfit)
- Recommended: -0.08 to -0.12 vs baseline

**Example:**
```
Baseline:     NRMSE = 0.70
Recommended:  NRMSE = 0.62 (improvement of 0.08)
```

---

## 📁 Results Structure

After running ablation study:

```
ablation_results/
├── challenge1/
│   ├── c1_baseline/
│   │   ├── config.json
│   │   ├── results.json
│   │   ├── stdout.txt
│   │   └── weights_challenge_1.pt
│   ├── c1_light/
│   ├── c1_medium/
│   ├── c1_heavy/
│   ├── c1_recommended/
│   └── summary.csv                  # Compare all results
│
└── challenge2/
    ├── c2_baseline/
    ├── c2_light/
    ├── c2_medium/
    ├── c2_heavy/
    ├── c2_recommended/
    └── summary.csv
```

---

## 🔍 How to Analyze Results

### 1. Quick Summary

```bash
cat ablation_results/challenge1/summary.txt
cat ablation_results/challenge2/summary.txt
```

### 2. Compare NRMSE Scores

```python
import pandas as pd

# Load results
c1 = pd.read_csv('ablation_results/challenge1/summary.csv')
c2 = pd.read_csv('ablation_results/challenge2/summary.csv')

# Sort by NRMSE
print(c1.sort_values('test_nrmse'))
print(c2.sort_values('test_nrmse'))

# Best configuration
best_c1 = c1.loc[c1['test_nrmse'].idxmin()]
best_c2 = c2.loc[c2['test_nrmse'].idxmin()]

print(f"Best C1: {best_c1['augmentation']} (NRMSE: {best_c1['test_nrmse']:.6f})")
print(f"Best C2: {best_c2['augmentation']} (NRMSE: {best_c2['test_nrmse']:.6f})")
```

### 3. Calculate Final Competition Score

```python
# Final score = 0.30 × C1 + 0.70 × C2

for aug in ['none', 'light', 'medium', 'heavy', 'recommended']:
    c1_nrmse = c1[c1['augmentation'] == aug]['test_nrmse'].values[0]
    c2_nrmse = c2[c2['augmentation'] == aug]['test_nrmse'].values[0]

    final = 0.30 * c1_nrmse + 0.70 * c2_nrmse

    print(f"{aug:15s}: C1={c1_nrmse:.6f}, C2={c2_nrmse:.6f}, Final={final:.6f}")
```

---

## 🎯 Recommended Strategy

### Phase 1a: Quick Validation (1 day)

**Run quick test (10 epochs):**
```bash
python run_ablation_study.py --challenge both --quick
```

**Goal:** Identify if augmentation helps
**Decision:** If any augmentation beats baseline → Proceed to Phase 1b

### Phase 1b: Full Training (2-3 days)

**Train best 2-3 configurations:**
```bash
# Train baseline
python EEGMamba/train_challenge1_multi_release.py \
  --augmentation none --epochs 100

# Train recommended
python EEGMamba/train_challenge1_multi_release.py \
  --augmentation recommended --epochs 100
```

**Goal:** Get best NRMSE scores
**Decision:** Use best config for final submission

### Phase 1c: Ensemble (Optional)

If time permits, ensemble top 2-3 models:
- Baseline
- Recommended
- Medium (if competitive)

**Expected improvement:** +0.01 to +0.03 NRMSE

---

## 🔧 Customizing Augmentation

### Create Custom Config

Edit `augmentation/eeg_augmentations.py`:

```python
@staticmethod
def my_custom_config():
    return EEGAugmentation(
        add_noise=True,
        noise_std=0.12,  # Custom value
        scale_signal=True,
        scale_range=(0.75, 1.25),  # Custom range
        temporal_shift=True,
        max_shift=20,  # Custom shift
        time_warp=False,
        channel_dropout=True,
        dropout_prob=0.08  # Custom dropout
    )
```

### Use in Training

```bash
python EEGMamba/train_challenge1_multi_release.py \
  --augmentation custom \
  --experiment_name my_custom
```

---

## ⚠️ Important Notes

### 1. Only Augment Training Data
- Augmentation applied ONLY to training set
- Validation and test sets use original data
- This is handled automatically

### 2. Computational Cost
- Augmentation adds ~5-10% training time
- Negligible compared to benefits

### 3. Reproducibility
- Set `--seed 2025` for reproducible results
- Same seed across all experiments

### 4. Overfitting Check
- If training loss << validation loss → Reduce augmentation
- If both losses high → Increase augmentation

---

## 📊 Tracking Progress

### During Training

Monitor these metrics:
```
Epoch 10/100
Train NRMSE: 0.75
Val NRMSE: 0.72    # Should be close to train
```

**Good signs:**
- Val NRMSE close to train NRMSE
- Both decreasing together
- Gap not widening

**Bad signs:**
- Val NRMSE >> Train NRMSE (overfitting)
- Val NRMSE not decreasing (underfitting)

### After Training

Compare experiments:
```
Baseline:     Val=0.70, Test=0.72
Light:        Val=0.68, Test=0.70  ✅ Improvement
Medium:       Val=0.65, Test=0.67  ✅ Best
Heavy:        Val=0.63, Test=0.70  ❌ Overfit
Recommended:  Val=0.66, Test=0.68  ✅ Good
```

Choose: Medium or Recommended

---

## 🎯 Decision Matrix

| Baseline NRMSE | Recommended Action |
|----------------|-------------------|
| > 0.85 | Use heavy augmentation |
| 0.75-0.85 | Use recommended augmentation |
| 0.65-0.75 | Use medium augmentation |
| < 0.65 | Baseline might be enough |

**Final decision:** Always run at least baseline + recommended, then compare.

---

## 🚀 Quick Start Commands

**Test everything quickly (10 epochs):**
```bash
python run_ablation_study.py --challenge both --quick
```

**Full ablation (100 epochs for C1, 50 for C2):**
```bash
python run_ablation_study.py --challenge both
```

**Single best config (after ablation):**
```bash
python EEGMamba/train_challenge1_multi_release.py \
  --augmentation recommended \
  --epochs 100 \
  --save_dir checkpoints/c1_final

python EEGMamba/train_challenge2_multi_release.py \
  --augmentation recommended \
  --epochs 50 \
  --save_dir checkpoints/c2_final
```

---

## ✅ Success Criteria

**Ablation study successful if:**
- ✅ At least one augmentation beats baseline
- ✅ Improvement is consistent (val and test)
- ✅ Final score < 0.80 (good) or < 0.65 (excellent)

**Use augmentation for final submission if:**
- Improves NRMSE by ≥0.02
- Validation and test NRMSE both improve
- Training is stable

---

**Created:** October 1, 2025
**Last Updated:** October 1, 2025
**Status:** Ready for Testing
