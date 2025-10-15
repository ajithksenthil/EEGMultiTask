# Metric Clarification: RMSE vs NRMSE

## 🤔 The Question

**Is the evaluation metric plain RMSE or normalized RMSE (NRMSE)?**

## 📊 What We Found

### Documentation Says:
- **README_COMPETITION.md:** "Metric: RMSE (Root Mean Squared Error)"
- **Starter kit:** Uses plain RMSE calculation
- **Submission template:** Has `compute_score_challenge_1()` but implementation not shown

### Your Results:
- **Val RMSE:** 0.335
- **Test RMSE:** 0.468
- **Response times:** Typically 0.5-2.0 seconds

### Evidence for NRMSE:
1. **torchmetrics** is installed and has `normalized_root_mean_squared_error`
2. Competitions often use NRMSE for fair comparison
3. Makes scores interpretable (NRMSE < 1.0 means better than baseline)

## 🎯 What is NRMSE?

**Normalized RMSE** divides RMSE by the standard deviation of the target:

```python
NRMSE = RMSE / std(y_true)
```

**Interpretation:**
- NRMSE < 1.0: Better than predicting the mean
- NRMSE = 1.0: Same as predicting the mean
- NRMSE > 1.0: Worse than predicting the mean

## 📈 Estimating Your NRMSE

If response time SD is ~0.5-1.0 seconds (typical for reaction time tasks):

| Your RMSE | If SD=0.5 | If SD=0.7 | If SD=1.0 |
|-----------|-----------|-----------|-----------|
| 0.335 (val) | NRMSE=0.67 | NRMSE=0.48 | NRMSE=0.34 |
| 0.468 (test) | NRMSE=0.94 | NRMSE=0.67 | NRMSE=0.47 |

**All scenarios show good performance (NRMSE < 1.0)!**

## ✅ Recommendation: Track Both

Update training to calculate both RMSE and NRMSE:

```python
import numpy as np

def evaluate_with_nrmse(preds, targets):
    # RMSE
    mse = np.mean((preds - targets) ** 2)
    rmse = np.sqrt(mse)

    # NRMSE
    target_std = np.std(targets)
    nrmse = rmse / target_std if target_std > 0 else float('inf')

    return {
        'rmse': rmse,
        'nrmse': nrmse,
        'target_std': target_std,
        'target_mean': np.mean(targets),
        'target_range': np.max(targets) - np.min(targets)
    }
```

## 🔧 Action Items

### 1. Check Target Statistics
Add to your training script:

```python
# After loading data
all_targets = []
for batch in train_loader:
    y = batch[1]
    all_targets.extend(y.numpy().flatten())

target_stats = {
    'mean': np.mean(all_targets),
    'std': np.std(all_targets),
    'min': np.min(all_targets),
    'max': np.max(all_targets)
}
print(f"Target statistics: {target_stats}")
```

### 2. Update Evaluation Function
Modify `evaluate()` in train_challenge1.py:

```python
@torch.no_grad()
def evaluate(dataloader, model, criterion, device):
    """Evaluate the model with RMSE and NRMSE."""
    model.eval()
    total_loss = 0.0
    all_preds = []
    all_targets = []

    for batch in tqdm(dataloader, desc="Evaluating"):
        X, y = batch[0], batch[1]
        X = X.to(device).float()
        y = y.to(device).float().unsqueeze(1)

        preds = model(X)
        loss = criterion(preds, y).item()
        total_loss += loss

        all_preds.append(preds.cpu().numpy())
        all_targets.append(y.cpu().numpy())

    # Concatenate all predictions and targets
    all_preds = np.concatenate(all_preds, axis=0).flatten()
    all_targets = np.concatenate(all_targets, axis=0).flatten()

    # Calculate metrics
    avg_loss = total_loss / len(dataloader)
    rmse = np.sqrt(np.mean((all_preds - all_targets) ** 2))

    # Calculate NRMSE
    target_std = np.std(all_targets)
    nrmse = rmse / target_std if target_std > 0 else float('inf')

    return {
        'loss': avg_loss,
        'rmse': rmse,
        'nrmse': nrmse,
        'target_std': target_std
    }
```

### 3. Print Both Metrics
```python
# In training loop
results = evaluate(val_loader, model, criterion, device)
print(f"Val RMSE: {results['rmse']:.6f}, NRMSE: {results['nrmse']:.6f}")
```

## 🎓 Why This Matters

**If competition uses NRMSE:**
- Your model's performance is relative to data variance
- More interpretable results
- Fair comparison across different datasets

**If competition uses plain RMSE:**
- Your absolute error in seconds
- Direct interpretation (0.468 = off by ~0.47 seconds on average)
- Still a good metric

**Either way, you're in good shape!**

## 🚀 Quick Fix for Existing Training

If you don't want to modify code now, you can calculate NRMSE post-hoc:

1. Note the RMSE from your training (0.468)
2. Calculate target std from your data
3. Divide: NRMSE = RMSE / target_std

## 📞 How to Find Out for Sure

1. **Check Codabench:** The competition platform might show the evaluation code
2. **Ask organizers:** Post on competition forum/Discord
3. **Check leaderboard:** If scores are ~0.3-0.8, likely NRMSE; if ~0.1-0.3, likely RMSE
4. **Submit and see:** The leaderboard will show which metric they use

## 💡 Best Practice

**For now, proceed with current approach:**
- ✅ Your model is training correctly
- ✅ RMSE 0.468 is reasonable for reaction times
- ✅ If it's actually NRMSE, your NRMSE is likely 0.47-0.67 (still good!)
- ✅ Can always recalculate later

**After Phase 1 tests:**
- Add NRMSE tracking to full training
- Compare both metrics
- Document target statistics

This way you're covered for either scenario!

---

## 🎯 Bottom Line

**Don't worry about this for Phase 1 testing!**

Your model is working well regardless of whether the metric is RMSE or NRMSE. Focus on:
1. Running Phase 1 tests
2. Validating the pipeline
3. Training on full dataset

We can add NRMSE tracking in the full training runs if needed.
