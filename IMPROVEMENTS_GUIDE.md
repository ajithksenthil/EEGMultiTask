# 🚀 Algorithmic Improvements Guide

**Complete guide to all research-backed improvements for the EEG Foundation Challenge**

Based on: `Algorithmic_Improvement.md` research recommendations

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [Available Improvements](#available-improvements)
3. [Quick Start](#quick-start)
4. [Detailed Configuration](#detailed-configuration)
5. [Ablation Studies](#ablation-studies)
6. [Expected Performance Gains](#expected-performance-gains)
7. [Best Practices](#best-practices)

---

## Overview

All improvements are **modular and toggleable** via command-line flags. This allows:
- Easy A/B testing (with vs without each improvement)
- Systematic ablation studies to find the best combination
- No code changes required - just flag modifications

### Implementation Status

✅ **Fully Implemented:**
1. Data Augmentation (5 presets)
2. Loss Balancing (4 strategies)
3. Domain Adversarial Training (subject-invariant features)
4. Demographic Integration (age, sex)

🔄 **Requires Training Scripts Update:**
- Add command-line flags for new improvements
- Integrate into training loops

---

## Available Improvements

### 1. Data Augmentation

**Purpose:** Improve robustness and generalization by training on perturbed signals

**Methods:**
- Additive Gaussian noise
- Random scaling (amplitude)
- Temporal shifting (circular)
- Time warping (non-linear stretching)
- Channel dropout

**Configurations:**
```bash
--augmentation none          # Baseline (no augmentation)
--augmentation light         # Minimal (noise σ=0.05, scale 0.9-1.1)
--augmentation medium        # Balanced (noise σ=0.1, scale 0.8-1.2, shift ±10)
--augmentation heavy         # Maximum (medium + time warp + dropout)
--augmentation recommended   # Research-backed (noise σ=0.1, scale 0.85-1.15, shift ±15, dropout 5%)
```

**Expected NRMSE improvement:** -0.05 to -0.12 vs baseline

**Files:**
- `EEGMamba/augmentation/eeg_augmentations.py`
- `EEGMamba/augmentation/augmented_dataset.py`

---

### 2. Loss Balancing

**Purpose:** Properly weight multiple task losses (e.g., regression + classification in Challenge 1)

**Strategies:**

#### a) Equal Weighting (Baseline)
```bash
--loss_balance equal
```
Simple average of all losses. May cause one task to dominate.

#### b) Manual Weighting
```bash
--loss_balance manual --loss_weights regression:0.7,classification:0.3
```
User-specified weights. Good for quick testing.

#### c) Uncertainty Weighting (Recommended)
```bash
--loss_balance uncertainty
```
Learns task-specific uncertainties (Kendall et al., 2018).
- Tasks with higher uncertainty get lower weight
- Automatically balances losses
- No hyperparameter tuning needed

#### d) GradNorm
```bash
--loss_balance gradnorm --gradnorm_alpha 1.5
```
Balances gradient magnitudes across tasks.
- More complex to implement
- Requires gradient computation per task

**Expected improvement:** +0.02 to +0.05 NRMSE when tasks are imbalanced

**Files:**
- `EEGMamba/improvements/loss_balancing.py`

---

### 3. Domain Adversarial Training

**Purpose:** Learn subject-invariant EEG features for better cross-subject generalization

**How it works:**
- Add domain classifier that predicts subject ID from features
- Use gradient reversal to train encoder to fool domain classifier
- Result: Features that are predictive of task but NOT of subject

**Configurations:**

#### a) Disabled (Baseline)
```bash
--domain_adv disabled
```
No domain adversarial training.

#### b) Light
```bash
--domain_adv light
```
- λ_max = 0.5 (moderate gradient reversal)
- domain_weight = 0.3 (low domain loss weight)
- Small domain classifier

#### c) Recommended
```bash
--domain_adv recommended
```
- λ_max = 1.0 (full gradient reversal)
- domain_weight = 0.5 (balanced)
- Medium domain classifier

#### d) Strong
```bash
--domain_adv strong
```
- λ_max = 1.5 (strong gradient reversal)
- domain_weight = 1.0 (equal to task loss)
- Large domain classifier

**Expected improvement:** +0.05 to +0.15 NRMSE for cross-subject tasks (Challenge 2)

**Files:**
- `EEGMamba/improvements/domain_adversarial.py`

---

### 4. Demographic Integration

**Purpose:** Use age, sex, and site information to improve predictions

**Methods:**

#### a) Disabled (Baseline)
```bash
--demographics disabled
```
No demographic information used.

#### b) Concatenation
```bash
--demographics concat
```
Concatenate demographic features to EEG features before final layer.
- Simple and fast
- May not fully exploit demographic info

#### c) FiLM (Recommended)
```bash
--demographics film
```
Feature-wise Linear Modulation: modulate EEG features based on demographics.
- `y = γ(demographics) * x + β(demographics)`
- More expressive than concatenation
- Better integration of demographic info

#### d) Full Demographics
```bash
--demographics full
```
Use age, sex, AND site information (if available).

**Expected improvement:** +0.01 to +0.05 NRMSE, especially for clinical predictions

**Files:**
- `EEGMamba/improvements/demographic_features.py`

---

## Quick Start

### Test Single Improvement

**Baseline (no improvements):**
```bash
python EEGMamba/train_challenge1_multi_release.py \
  --augmentation none \
  --loss_balance equal \
  --domain_adv disabled \
  --demographics disabled \
  --epochs 100
```

**With recommended augmentation only:**
```bash
python EEGMamba/train_challenge1_multi_release.py \
  --augmentation recommended \
  --loss_balance equal \
  --domain_adv disabled \
  --demographics disabled \
  --epochs 100
```

**With all recommended improvements:**
```bash
python EEGMamba/train_challenge1_multi_release.py \
  --augmentation recommended \
  --loss_balance uncertainty \
  --domain_adv recommended \
  --demographics film \
  --epochs 100
```

### Quick Ablation Study (3 configs, ~6 hours)

```bash
python run_comprehensive_ablation.py --mode quick --challenge 1
```

Tests:
1. Baseline (no improvements)
2. All recommended settings
3. Conservative combination

### Staged Ablation Study (25+ configs, ~3-5 days)

```bash
python run_comprehensive_ablation.py --mode staged --challenge 1
```

Tests:
1. Each improvement individually
2. Promising pairwise combinations
3. Full combinations

---

## Detailed Configuration

### Training Script Flags (To Be Added)

**Augmentation:**
- `--augmentation`: `none|light|medium|heavy|recommended`

**Loss Balancing:**
- `--loss_balance`: `equal|manual|uncertainty|gradnorm`
- `--loss_weights`: (for manual) `task1:weight1,task2:weight2`
- `--gradnorm_alpha`: (for gradnorm) float, default=1.5

**Domain Adversarial:**
- `--domain_adv`: `disabled|light|recommended|strong`
- `--domain_lambda_max`: float, max gradient reversal strength
- `--domain_weight`: float, domain loss weight

**Demographics:**
- `--demographics`: `disabled|concat|film|full`
- `--demographic_features`: `age,sex` or `age,sex,site`

**Other:**
- `--experiment_name`: Name for tracking results
- `--save_dir`: Where to save checkpoints

---

## Ablation Studies

### Strategy

**Phase 1: Individual Testing**
Test each improvement separately to measure individual impact.

**Phase 2: Pairwise Combinations**
Test best 2-3 improvements together.

**Phase 3: Full Optimization**
Test all improvements together with various configurations.

### Running Ablation Studies

#### Option 1: Manual (Full Control)

Test baseline:
```bash
python EEGMamba/train_challenge1_multi_release.py \
  --augmentation none \
  --experiment_name baseline \
  --epochs 100
```

Test augmentation:
```bash
python EEGMamba/train_challenge1_multi_release.py \
  --augmentation recommended \
  --experiment_name aug_recommended \
  --epochs 100
```

Compare results in `ablation_results/`.

#### Option 2: Automated (Quick)

```bash
# Quick test (5 epochs, 3 configs)
python run_comprehensive_ablation.py --mode quick

# Staged test (10 epochs, 25 configs)
python run_comprehensive_ablation.py --mode staged

# View results
cat comprehensive_ablation_results/quick/summary.txt
```

### Analyzing Results

**CSV Summary:**
```bash
cat comprehensive_ablation_results/staged/summary.csv
```

**Best Configuration:**
```python
import pandas as pd

df = pd.read_csv('comprehensive_ablation_results/staged/summary.csv')
best = df.sort_values('test_nrmse').iloc[0]

print(f"Best Config: {best['experiment']}")
print(f"Test NRMSE: {best['test_nrmse']:.6f}")
print(f"Augmentation: {best['augmentation']}")
print(f"Loss Balance: {best['loss_balance']}")
print(f"Domain Adv: {best['domain_adv']}")
print(f"Demographics: {best['demographics']}")
```

---

## Expected Performance Gains

Based on research literature and typical improvements:

### Individual Improvements

| Improvement | Expected NRMSE Gain | Challenge 1 | Challenge 2 |
|------------|---------------------|-------------|-------------|
| Augmentation (recommended) | -0.05 to -0.12 | ✅ High | ✅ High |
| Loss Balancing (uncertainty) | -0.02 to -0.05 | ✅ Medium | ⚠️ Low* |
| Domain Adversarial (recommended) | -0.05 to -0.15 | ⚠️ Low | ✅ Very High |
| Demographics (film) | -0.01 to -0.05 | ⚠️ Low | ✅ Medium |

*Challenge 2 has one main task (p-factor), so loss balancing less critical

### Combined Improvements

**Conservative Estimate:**
- Baseline: NRMSE = 0.75
- With all improvements: NRMSE = 0.62-0.65
- **Improvement: -0.10 to -0.13**

**Optimistic Estimate:**
- Baseline: NRMSE = 0.75
- With all improvements: NRMSE = 0.55-0.60
- **Improvement: -0.15 to -0.20**

### Competition Score Impact

Final Score = 0.30 × C1_NRMSE + 0.70 × C2_NRMSE

**Example:**
```
Baseline:
  C1 = 0.70, C2 = 0.75
  Final = 0.30 × 0.70 + 0.70 × 0.75 = 0.735

With Improvements:
  C1 = 0.62, C2 = 0.60
  Final = 0.30 × 0.62 + 0.70 × 0.60 = 0.606

Improvement: -0.129 (17.6% better!)
```

---

## Best Practices

### 1. Start Simple

**Day 1-2:** Run baseline + recommended augmentation
- Establishes performance floor
- Augmentation has highest ROI

### 2. Test Systematically

**Day 3-4:** Add one improvement at a time
- Loss balancing (if Challenge 1)
- Domain adversarial (if Challenge 2)
- Demographics (both challenges)

### 3. Combine Best Performers

**Day 5-6:** Combine top 2-3 improvements
- May have synergistic effects
- Watch for diminishing returns

### 4. Monitor for Overfitting

**Warning signs:**
- Val NRMSE >> Test NRMSE
- Training loss << Validation loss
- Performance degrades with more improvements

**Solutions:**
- Reduce augmentation intensity
- Increase dropout
- Add early stopping
- Use smaller domain classifier

### 5. Final Ensemble (Optional)

If time permits:
```bash
# Train 3-5 models with different seeds
for seed in 2025 2026 2027; do
  python EEGMamba/train_challenge1_multi_release.py \
    --augmentation recommended \
    --loss_balance uncertainty \
    --domain_adv recommended \
    --demographics film \
    --seed $seed \
    --experiment_name final_seed_$seed
done

# Average predictions at inference
python ensemble_predictions.py --models final_seed_*
```

Expected improvement: +0.01 to +0.03 NRMSE

---

## Troubleshooting

### Domain Adversarial Training Unstable

**Symptoms:**
- Domain loss diverges
- Task loss oscillates
- Model doesn't converge

**Solutions:**
1. Reduce `domain_weight` from 0.5 to 0.3
2. Use slower λ schedule (increase λ_max gradually)
3. Start with `--domain_adv light`
4. Increase domain classifier dropout

### Loss Balancing Not Helping

**Symptoms:**
- Uncertainty weights don't change
- Manual weights worse than equal

**Solutions:**
1. Check if tasks are actually imbalanced
2. Ensure loss scales are comparable (normalize)
3. Try GradNorm instead of uncertainty
4. May not need it if tasks are already balanced

### Augmentation Hurts Performance

**Symptoms:**
- Augmented model worse than baseline
- Training unstable

**Solutions:**
1. Reduce augmentation intensity (`heavy` → `medium` → `light`)
2. Check if augmentation is applied to val/test (should NOT be)
3. Ensure labels are still valid after augmentation
4. Try fewer augmentation types (disable time warp or channel dropout)

### Demographics Have No Effect

**Possible reasons:**
1. Demographic info not provided to model (check data loading)
2. Demographics not predictive for this task
3. Model has enough capacity to learn from EEG alone
4. Feature normalization issues

**Solutions:**
- Check demographic features are not all the same value
- Verify demographics are correctly encoded (sex: 0/1, age: normalized)
- Try stronger integration (concat → film)

---

## Summary: Recommended Workflow

### For Challenge 1 (Response Time Prediction)

**Priority order:**
1. ⭐⭐⭐ Augmentation (recommended)
2. ⭐⭐ Loss balancing (uncertainty)
3. ⭐ Demographics (film)
4. Domain adversarial (light)

**Quick command:**
```bash
python EEGMamba/train_challenge1_multi_release.py \
  --augmentation recommended \
  --loss_balance uncertainty \
  --demographics film \
  --epochs 100
```

### For Challenge 2 (P-Factor Prediction)

**Priority order:**
1. ⭐⭐⭐ Domain adversarial (recommended)
2. ⭐⭐⭐ Augmentation (recommended)
3. ⭐⭐ Demographics (film)
4. Loss balancing (equal is fine)

**Quick command:**
```bash
python EEGMamba/train_challenge2_multi_release.py \
  --augmentation recommended \
  --domain_adv recommended \
  --demographics film \
  --epochs 50
```

---

## Files Reference

```
EEGMultiTask/
├── EEGMamba/
│   ├── augmentation/
│   │   ├── eeg_augmentations.py        # Augmentation methods
│   │   ├── augmented_dataset.py        # Dataset wrappers
│   │   └── __init__.py
│   │
│   ├── improvements/
│   │   ├── loss_balancing.py           # Multi-task loss balancing
│   │   ├── domain_adversarial.py       # DANN for subject-invariance
│   │   ├── demographic_features.py     # Demographic integration
│   │   └── __init__.py
│   │
│   ├── train_challenge1_multi_release.py  # (Update with new flags)
│   └── train_challenge2_multi_release.py  # (Update with new flags)
│
├── run_ablation_study.py                # Data augmentation ablation
├── run_comprehensive_ablation.py        # All improvements ablation
│
└── IMPROVEMENTS_GUIDE.md                # This file
```

---

## Next Steps

**To enable all improvements:**

1. **Update training scripts** to accept new flags:
   - Add argument parser entries
   - Integrate improvement modules
   - Modify training loops

2. **Test individually:**
   - Run baseline
   - Run each improvement separately
   - Measure impact

3. **Systematic ablation:**
   - Use `run_comprehensive_ablation.py`
   - Analyze results
   - Select best configuration

4. **Final training:**
   - Train with best configuration
   - Use for competition submission

---

**Created:** October 3, 2025
**Last Updated:** October 3, 2025
**Status:** Improvements implemented, training scripts need integration
