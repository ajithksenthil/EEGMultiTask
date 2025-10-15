# Option 1: Simple & Fast Approach - Execution Plan

## 🎯 Goal
Complete both Challenge 1 and Challenge 2 using only CCD task from R5 dataset.

## ✅ Why This Works
- You already proved CCD works (R1_mini: RMSE 0.468)
- R5_mini CCD has 60 recordings from 20 subjects
- Both challenges can use CCD data
- Fast iteration, proven approach

## 📋 Step-by-Step Execution

### Phase 1: Quick Validation on Mini (2-3 hours)
**Goal:** Verify pipeline end-to-end with 10 epochs

#### Step 1.1: Test Challenge 1 (30-45 minutes)
```bash
# On Google Colab
cd EEGMultiTask/EEGMamba
python train_challenge1.py \
    --data_dir ../data \
    --release R5 \
    --mini True \
    --batch_size 128 \
    --epochs 10 \
    --lr 1e-3 \
    --cuda 0 \
    --save_dir checkpoints/challenge1_test
```

**Success Criteria:**
- ✅ Trains without errors
- ✅ RMSE < 0.6 (should be similar to your R1 results)
- ✅ Takes ~5-10 minutes

#### Step 1.2: Test Challenge 2 (30-45 minutes)
```bash
# On Google Colab
cd EEGMultiTask/EEGMamba
python train_challenge2.py \
    --data_dir ../data \
    --releases R5 \
    --mini True \
    --batch_size 128 \
    --epochs 10 \
    --lr 2e-3 \
    --cuda 0 \
    --save_dir checkpoints/challenge2_test
```

**Success Criteria:**
- ✅ Trains without errors
- ✅ MAE < 1.0 (reasonable baseline)
- ✅ Takes ~5-10 minutes

#### Step 1.3: Validate Outputs (15 minutes)
```bash
# Check that models saved correctly
ls -lh checkpoints/challenge1_test/
ls -lh checkpoints/challenge2_test/

# Quick inference test
python -c "
import torch
model1 = torch.load('checkpoints/challenge1_test/best_model.pt')
model2 = torch.load('checkpoints/challenge2_test/best_model.pt')
print('✅ Both models load successfully')
"
```

**Decision Point:**
- ✅ If tests pass → Proceed to Phase 2
- ❌ If tests fail → Debug before proceeding

---

### Phase 2: Download Full R5 Dataset (2-4 hours)

#### Step 2.1: Check Dataset Size
```python
# On Colab, estimate download size
from eegdash.dataset import EEGChallengeDataset

dataset = EEGChallengeDataset(
    task="contrastChangeDetection",
    release="R5",
    mini=False,  # Full dataset
    cache_dir="data_check"
)

print(f"Total recordings: {len(dataset.datasets)}")
print(f"Subjects: {len(set([d.description['subject'] for d in dataset.datasets]))}")
```

**Expected:**
- Mini: 60 recordings from 20 subjects
- Full: ~200-500 recordings from ~100-200 subjects (estimate)

#### Step 2.2: Download to Colab
**Method A: Direct download via EEGDash (Recommended)**
```python
# In Colab notebook
from eegdash.dataset import EEGChallengeDataset

# This will auto-download full R5
dataset = EEGChallengeDataset(
    task="contrastChangeDetection",
    release="R5",
    mini=False,
    cache_dir="/content/data/R5"
)

# Preload all data
from joblib import Parallel, delayed
raws = Parallel(n_jobs=2)(
    delayed(lambda d: d.raw)(d) for d in dataset.datasets
)

print(f"✅ Downloaded {len(dataset.datasets)} recordings")
```

**Method B: Upload from local (if you download first)**
```bash
# On your Mac
cd /Users/ajithsenthil/Desktop/EEGMultiTask

# Download locally (takes 2-4 hours)
python -c "
from eegdash.dataset import EEGChallengeDataset
dataset = EEGChallengeDataset(
    task='contrastChangeDetection',
    release='R5',
    mini=False,
    cache_dir='data/R5_full'
)
"

# Compress
tar -czf R5_full.tar.gz data/R5_full/

# Upload to Google Drive, then in Colab:
!cp /content/drive/MyDrive/R5_full.tar.gz .
!tar -xzf R5_full.tar.gz
```

**Note:** Method A is easier; Method B gives you a local copy

---

### Phase 3: Full Training - Challenge 1 (6-10 hours)

#### Step 3.1: Start Training
```bash
# On Google Colab
cd EEGMultiTask/EEGMamba

# Full training run
python train_challenge1.py \
    --data_dir ../data \
    --release R5 \
    --mini False \
    --batch_size 128 \
    --epochs 100 \
    --lr 1e-3 \
    --n_layer 12 \
    --use_pretrained False \
    --cuda 0 \
    --save_dir checkpoints/challenge1_final
```

**Training Parameters Explained:**
- `batch_size 128`: Good balance of speed/memory
- `epochs 100`: Enough for convergence
- `lr 1e-3`: Worked well in your mini test
- `n_layer 12`: Standard EEGMamba depth
- `use_pretrained False`: No pretrained weights available yet

#### Step 3.2: Monitor Training
```python
# Watch training progress
# Look for:
# - Train/Val RMSE decreasing
# - No overfitting (val not increasing)
# - Best model saved

# Expected timeline:
# - ~5-8 minutes per epoch
# - ~100 epochs = 8-13 hours
# - Use Colab Pro to avoid session timeout
```

#### Step 3.3: Expected Results
Based on your mini results and typical scaling:
- **Mini RMSE:** 0.335 (val), 0.468 (test)
- **Full RMSE target:** < 0.40 (test)
- **Acceptable:** < 0.50
- **Good:** < 0.35
- **Excellent:** < 0.30

---

### Phase 4: Full Training - Challenge 2 (4-8 hours)

#### Step 4.1: Start Training
```bash
# On Google Colab
cd EEGMultiTask/EEGMamba

python train_challenge2.py \
    --data_dir ../data \
    --releases R5 \
    --mini False \
    --batch_size 128 \
    --epochs 50 \
    --lr 2e-3 \
    --n_layer 12 \
    --use_pretrained False \
    --cuda 0 \
    --save_dir checkpoints/challenge2_final
```

**Training Parameters:**
- `epochs 50`: P-factor may converge faster
- `lr 2e-3`: Slightly higher LR for regression
- Uses L1 loss (MAE metric)

#### Step 4.2: Expected Timeline
- ~5-8 minutes per epoch
- ~50 epochs = 4-7 hours
- Should complete overnight

#### Step 4.3: Expected Results
No baseline yet, but reasonable targets:
- **MAE < 1.0:** Acceptable
- **MAE < 0.8:** Good
- **MAE < 0.6:** Excellent

---

### Phase 5: Download Models and Create Submission (1-2 hours)

#### Step 5.1: Download Weights from Colab
```python
# In Colab
from google.colab import files

# Download Challenge 1 weights
files.download('EEGMamba/checkpoints/challenge1_final/weights_challenge_1.pt')

# Download Challenge 2 weights
files.download('EEGMamba/checkpoints/challenge2_final/weights_challenge_2.pt')
```

#### Step 5.2: Place Weights Locally
```bash
# On your Mac
cd /Users/ajithsenthil/Desktop/EEGMultiTask

# Move downloaded weights to project
mv ~/Downloads/weights_challenge_1.pt .
mv ~/Downloads/weights_challenge_2.pt .
```

#### Step 5.3: Test Submission Locally
```bash
# Verify submission.py works
python submission.py

# Expected output:
# ✅ Challenge 1 model loaded
# ✅ Challenge 2 model loaded
# ✅ Test predictions generated
```

#### Step 5.4: Create Submission Package
```bash
python prepare_submission.py

# This creates: submission.zip
# Contains:
# - submission.py
# - weights_challenge_1.pt
# - weights_challenge_2.pt
# - models/ directory
# - requirements.txt
```

#### Step 5.5: Final Validation
```bash
# Unzip and test
unzip -t submission.zip

# Check file sizes
unzip -l submission.zip

# Should see:
# - submission.py (~5-10 KB)
# - weights_challenge_1.pt (~10-50 MB)
# - weights_challenge_2.pt (~10-50 MB)
# - models/ (multiple files)
```

---

## 📊 Timeline Summary

| Phase | Task | Duration | Can Do |
|-------|------|----------|--------|
| 1 | Quick validation (10 epochs) | 2-3 hours | Today |
| 2 | Download full R5 | 2-4 hours | Today/Tonight |
| 3 | Train Challenge 1 (100 epochs) | 8-13 hours | Overnight |
| 4 | Train Challenge 2 (50 epochs) | 4-7 hours | Next day |
| 5 | Create submission | 1-2 hours | Next day |
| **TOTAL** | **End-to-end** | **17-29 hours** | **2-3 days** |

## 💰 Cost Estimate

### Using Google Colab Pro ($10/month):
- Phase 1: Free tier OK
- Phase 2: Free tier OK (download)
- Phase 3: ~8-13 hours GPU
- Phase 4: ~4-7 hours GPU
- **Total: ~15-20 hours GPU time**
- **Cost: $10 for Colab Pro** (unlimited)

### Using GCP (if preferred):
- T4 GPU: $0.35/hour
- Total: 15-20 hours = $5-7
- Plus $300 free credits = **Effectively free**

## 🎯 Success Criteria Checklist

### After Phase 1 (Validation):
- [ ] Challenge 1 trains without errors (10 epochs)
- [ ] Challenge 2 trains without errors (10 epochs)
- [ ] RMSE < 0.6 on validation
- [ ] MAE < 1.0 on validation
- [ ] Models save correctly

### After Phase 3 (Challenge 1 Full):
- [ ] Training completes 100 epochs
- [ ] Validation RMSE < 0.45
- [ ] Test RMSE < 0.50
- [ ] Best model saved
- [ ] No major overfitting

### After Phase 4 (Challenge 2 Full):
- [ ] Training completes 50 epochs
- [ ] Validation MAE < 0.85
- [ ] Test MAE < 1.0
- [ ] Best model saved
- [ ] Predictions make sense

### After Phase 5 (Submission):
- [ ] Both weights downloaded
- [ ] submission.py runs locally
- [ ] submission.zip created
- [ ] All required files included
- [ ] File size < 100 MB
- [ ] Ready to submit!

## 🚀 Let's Start!

### Immediate Next Action (Right Now):

**Create Colab notebook for Phase 1 testing**

I can create:
1. A Colab notebook with all Phase 1 tests ready to run
2. Modified training scripts for 10-epoch quick tests
3. A checklist to track progress

Which would you like me to create first?

## 📝 Notes

### Things to Watch:
1. **Colab session timeout:** Use Colab Pro or keep browser open
2. **Memory issues:** Reduce batch size if OOM errors
3. **Data download:** May take longer on slow internet
4. **Shape mismatches:** You saw these before, they're warnings not errors

### Backup Plans:
- If Colab times out: Use GCP instead
- If memory issues: Reduce batch size to 64
- If convergence slow: Try lr=5e-4
- If results poor: Can iterate with hyperparameters

### After Submission:
If time permits, you can:
- Try different hyperparameters
- Add pretraining from passive tasks
- Ensemble multiple models
- Submit improved version

---

**Ready to proceed?** Let me know and I'll create the Phase 1 test scripts!
