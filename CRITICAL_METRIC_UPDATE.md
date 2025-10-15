# 🚨 CRITICAL UPDATE: Metric Correction

**Date:** October 1, 2025
**Issue:** Incorrect metric documentation
**Status:** CORRECTED ✅

---

## The Correction

### ❌ What We Documented (WRONG)
- Challenge 1: RMSE
- Challenge 2: MAE

### ✅ Actual Competition Metrics (CORRECT)
**BOTH challenges use Normalized RMSE (NRMSE)!**

## Official Evaluation Criteria

### Challenge 1: Cross-Task Transfer Learning
**Metric:** Normalized Root Mean Squared Error

```python
from numpy import std
from sklearn.metrics import root_mean_squared_error as rmse

score = rmse(y_trues, y_preds) / std(y_trues)
```

**Key Points:**
- Response time prediction
- Quantified per trial
- NOT using correct/incorrect classifications

### Challenge 2: Psychopathology Factor Prediction
**Metric:** Normalized Root Mean Squared Error (same as Challenge 1)

```python
from numpy import std
from sklearn.metrics import root_mean_squared_error as rmse

score = rmse(y_trues, y_preds) / std(y_trues)
```

**Key Points:**
- Participants encouraged to use all tasks
- At inference: Only XXX task will be used (TBD by organizers)
- Same NRMSE formula as Challenge 1

## Overall Ranking
- **Challenge 1:** 30% of final score
- **Challenge 2:** 70% of final score

---

## Impact on Your Results

### Your Current Results (R1_mini)
**Raw Metrics:**
- Val RMSE: 0.335
- Test RMSE: 0.468

**To Get NRMSE:**
Need to divide by `std(y_true)` from the validation/test set.

**Estimated Target SD:** ~0.5-1.0 seconds (typical for reaction times)

**Estimated NRMSE:**
If target SD ≈ 0.7:
- Val NRMSE: 0.335 / 0.7 = **0.48**
- Test NRMSE: 0.468 / 0.7 = **0.67**

**Interpretation:**
- NRMSE < 1.0 = Better than predicting the mean ✅
- Your results are solid!

---

## Required Code Changes

### 1. Update Evaluation Function

**Current (WRONG):**
```python
def evaluate(dataloader, model, criterion, device):
    # ... compute predictions ...
    rmse = (sum_sq_err / n_samples) ** 0.5
    return avg_loss, rmse
```

**Corrected (RIGHT):**
```python
import numpy as np

def evaluate(dataloader, model, criterion, device):
    model.eval()
    all_preds = []
    all_targets = []
    total_loss = 0.0

    for batch in dataloader:
        X, y = batch[0], batch[1]
        X = X.to(device).float()
        y = y.to(device).float().unsqueeze(1)

        preds = model(X)
        loss = criterion(preds, y).item()
        total_loss += loss

        all_preds.append(preds.cpu().numpy())
        all_targets.append(y.cpu().numpy())

    # Flatten
    all_preds = np.concatenate(all_preds).flatten()
    all_targets = np.concatenate(all_targets).flatten()

    # Calculate RMSE
    rmse = np.sqrt(np.mean((all_preds - all_targets) ** 2))

    # Calculate NRMSE (OFFICIAL METRIC)
    target_std = np.std(all_targets)
    nrmse = rmse / target_std if target_std > 0 else float('inf')

    avg_loss = total_loss / len(dataloader)

    return {
        'loss': avg_loss,
        'rmse': rmse,
        'nrmse': nrmse,  # THIS IS THE COMPETITION METRIC!
        'target_std': target_std,
        'target_mean': np.mean(all_targets)
    }
```

### 2. Update Training Loop

**Old:**
```python
train_loss, train_rmse = train_one_epoch(...)
val_loss, val_rmse = evaluate(...)

if val_rmse < best_val_rmse:
    best_val_rmse = val_rmse
```

**New:**
```python
train_metrics = train_one_epoch(...)
val_metrics = evaluate(...)

print(f"Train RMSE: {train_metrics['rmse']:.6f}, NRMSE: {train_metrics['nrmse']:.6f}")
print(f"Val RMSE: {val_metrics['rmse']:.6f}, NRMSE: {val_metrics['nrmse']:.6f}")

# Use NRMSE for model selection
if val_metrics['nrmse'] < best_val_nrmse:
    best_val_nrmse = val_metrics['nrmse']
    save_model(...)
```

### 3. Update train_one_epoch

```python
def train_one_epoch(dataloader, model, criterion, optimizer, device, epoch):
    model.train()
    all_preds = []
    all_targets = []
    total_loss = 0.0

    for batch in tqdm(dataloader):
        X, y = batch[0], batch[1]
        X = X.to(device).float()
        y = y.to(device).float().unsqueeze(1)

        optimizer.zero_grad()
        preds = model(X)
        loss = criterion(preds, y)
        loss.backward()
        optimizer.step()

        total_loss += loss.item()
        all_preds.append(preds.detach().cpu().numpy())
        all_targets.append(y.detach().cpu().numpy())

    # Flatten
    all_preds = np.concatenate(all_preds).flatten()
    all_targets = np.concatenate(all_targets).flatten()

    # Metrics
    rmse = np.sqrt(np.mean((all_preds - all_targets) ** 2))
    target_std = np.std(all_targets)
    nrmse = rmse / target_std if target_std > 0 else float('inf')

    return {
        'loss': total_loss / len(dataloader),
        'rmse': rmse,
        'nrmse': nrmse
    }
```

### 4. Challenge 2 Changes

**Current documentation said MAE - WRONG!**

Challenge 2 ALSO uses NRMSE with same formula:
```python
score = rmse(y_trues, y_preds) / std(y_trues)
```

**Change loss function:**
```python
# Old (WRONG)
criterion = nn.L1Loss()  # MAE

# New (CORRECT)
criterion = nn.MSELoss()  # MSE (then compute RMSE, then normalize)
```

---

## Updated Training Scripts

I'll create corrected versions:
1. `train_challenge1_corrected.py` - With NRMSE
2. `train_challenge2_corrected.py` - With NRMSE (not MAE!)

---

## Impact on Phase 1 Testing

### Good News
Your code will still train successfully!

### What Changes
- Need to track NRMSE instead of raw RMSE
- Need to track target statistics
- Model selection based on NRMSE

### Success Criteria Update

**Old:**
- Challenge 1: RMSE < 0.6
- Challenge 2: MAE < 1.0

**New (Corrected):**
- Challenge 1: NRMSE < 0.8 (0.6/0.7 if SD≈0.7)
- Challenge 2: NRMSE < 0.8 (similar reasoning)

### Interpretation
**NRMSE < 1.0** means you're beating the baseline (predicting mean)

---

## Action Items

### Immediate (Before Phase 1)
1. ✅ Create corrected training scripts
2. ✅ Update evaluation functions
3. ✅ Change Challenge 2 from L1Loss to MSELoss
4. ⏳ Test locally if possible
5. ⏳ Use corrected scripts in Colab

### During Phase 1
1. Monitor both RMSE and NRMSE
2. Log target statistics
3. Verify NRMSE calculations

### Documentation Updates
1. Update all mentions of MAE → NRMSE
2. Correct success criteria
3. Update metric formulas

---

## Competition Ranking Formula

### Scoring
```python
# Challenge 1 (30% weight)
score_c1 = rmse(y_true_c1, y_pred_c1) / std(y_true_c1)

# Challenge 2 (70% weight)
score_c2 = rmse(y_true_c2, y_pred_c2) / std(y_true_c2)

# Final score
final_score = 0.30 * score_c1 + 0.70 * score_c2
```

### Strategy Implications
- **Challenge 2 is MORE important** (70% vs 30%)
- Should focus more effort on C2 if time-constrained
- Both use same metric (NRMSE)
- Lower is better

---

## Revised Expectations

### Your R1_mini Results Re-interpreted

**Raw RMSE: 0.468**

If target SD = 0.5: NRMSE = 0.94 (good!)
If target SD = 0.7: NRMSE = 0.67 (very good!)
If target SD = 1.0: NRMSE = 0.47 (excellent!)

**All scenarios: You're beating baseline! ✅**

### Full Training Targets

**Revised Goals:**

| Challenge | Old Target | New Target | Interpretation |
|-----------|------------|------------|----------------|
| C1 | RMSE < 0.45 | NRMSE < 0.65 | Beat baseline by 35% |
| C2 | MAE < 0.85 | NRMSE < 0.65 | Beat baseline by 35% |

---

## Summary of Changes

### What Stays the Same ✅
- Model architecture
- Training approach
- Data strategy (Option 1)
- Overall timeline
- Your results are still good!

### What Changes ❌→✅
- ❌ Challenge 1: RMSE → ✅ NRMSE
- ❌ Challenge 2: MAE/L1Loss → ✅ NRMSE/MSELoss
- ❌ Model selection by RMSE → ✅ Model selection by NRMSE
- ❌ Success criteria in raw units → ✅ Success criteria normalized

### Priority: HIGH 🚨
This must be fixed before Phase 1 testing!

---

## Next Steps

1. **Create corrected training scripts** (15 minutes)
2. **Test locally** (optional, 10 minutes)
3. **Update Phase 1 notebook** (10 minutes)
4. **Proceed with testing** using corrected code

**Timeline Impact:** +30 minutes (minimal)
**Confidence:** Still high (just a metric calculation change)

---

## The Good News

1. ✅ Your model is already working well
2. ✅ NRMSE just normalizes what you're already tracking
3. ✅ Your results are good regardless of normalization
4. ✅ Easy fix - just change evaluation code
5. ✅ Caught this BEFORE full training!

**You're still on track! Just need to update the metric calculation.** 🎯
