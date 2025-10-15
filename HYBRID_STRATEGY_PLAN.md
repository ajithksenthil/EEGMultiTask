# 🎯 HYBRID STRATEGY: Complete Execution Plan

**Strategy:** Two-Phase Approach with Guaranteed Baseline
**Timeline:** 2-3 days (Phase 1), +3-4 days (Phase 2 if needed)
**Decision Date:** October 1, 2025
**Risk Level:** LOW - Guaranteed submission with optional enhancement

---

## 📋 Executive Summary

### What We're Doing

**Phase 1: Baseline with Mini Releases (2-3 days)**
- Train Challenge 1 on all available CCD data (657 recordings from 11 mini releases)
- Train Challenge 2 on all available CCD + SyS data (880 recordings from 11 mini releases)
- Validate entire pipeline end-to-end
- Create submission-ready models and code
- **GOAL:** Working submission with competitive scores

**Phase 2: Enhancement with Full Releases (Optional, if time/need)**
- Download full releases to access passive tasks
- Add pretraining for Challenge 1 (RS, SuS, MW → CCD)
- Add more tasks for Challenge 2 (all 6+ tasks)
- Retrain models for better performance
- **GOAL:** Improved scores if baseline isn't competitive

### Why This Works

✅ **Guaranteed Success:** Phase 1 alone gives us a valid submission
✅ **Risk Mitigation:** No dependency on large downloads or unknown data
✅ **Iterative Improvement:** Can enhance if needed, stop if good enough
✅ **Time Efficient:** 2-3 days to completion, not 5-7
✅ **Already Validated:** We know mini works (R1_mini success)

---

## 🎯 Phase 1: Baseline Training (Days 1-3)

### Day 1: Data & Code Preparation (4-6 hours)

#### Task 1.1: Update Data Loading Functions (1 hour)

**File:** `EEGMamba/preprocessing/preprocessing_hbn.py`

**Modifications needed:**
```python
def load_hbn_for_challenge1_multi_release(
    data_dir: Path,
    releases: list = None,  # e.g., ["R1", "R2", ..., "R11"]
    mini: bool = True,
    seed: int = 2025
):
    """
    Load Challenge 1 (CCD) data from MULTIPLE releases.
    Combines all CCD recordings across specified releases.
    """
    if releases is None:
        releases = [f"R{i}" for i in range(1, 12)]  # All R1-R11

    all_datasets = []

    for release in releases:
        try:
            # Load CCD from this release
            dataset = EEGChallengeDataset(
                release=release,
                task="contrastChangeDetection",
                mini=mini,
                cache_dir=data_dir / f"{release}_mini" if mini else data_dir / release
            )

            if len(dataset.datasets) > 0:
                all_datasets.extend(dataset.datasets)
                print(f"  Loaded {len(dataset.datasets)} recordings from {release}")
        except Exception as e:
            print(f"  ⚠️ Skipping {release}: {e}")
            continue

    print(f"\nTotal: {len(all_datasets)} recordings from {len(releases)} releases")

    # Split into train/val/test (70/15/15)
    return split_datasets(all_datasets, seed=seed)


def load_hbn_for_challenge2_multi_release(
    data_dir: Path,
    releases: list = None,
    tasks: list = None,  # e.g., ["contrastChangeDetection", "symbolSearch"]
    mini: bool = True,
    seed: int = 2025
):
    """
    Load Challenge 2 data from MULTIPLE releases and tasks.
    Combines all specified task recordings across releases.
    """
    if releases is None:
        releases = [f"R{i}" for i in range(1, 12)]

    if tasks is None:
        # Only tasks available in mini releases
        tasks = ["contrastChangeDetection", "symbolSearch"]

    all_datasets = []

    for release in releases:
        for task in tasks:
            try:
                dataset = EEGChallengeDataset(
                    release=release,
                    task=task,
                    mini=mini,
                    cache_dir=data_dir / f"{release}_{task}_mini" if mini else data_dir / f"{release}_{task}"
                )

                if len(dataset.datasets) > 0:
                    all_datasets.extend(dataset.datasets)
                    print(f"  Loaded {len(dataset.datasets)} recordings from {release}/{task}")
            except Exception as e:
                print(f"  ⚠️ Skipping {release}/{task}: {e}")
                continue

    print(f"\nTotal: {len(all_datasets)} recordings from {len(releases)} releases, {len(tasks)} tasks")

    # Split into train/val/test by SUBJECT (important for Challenge 2!)
    return split_datasets_by_subject(all_datasets, seed=seed)
```

**Status:** ⏳ TO DO

#### Task 1.2: Create Updated Training Scripts (1 hour)

**File 1:** `EEGMamba/train_challenge1_multi_release.py`
```python
"""
Challenge 1: Multi-Release Training
Uses all available CCD data from R1-R11 mini releases
Target: 657 recordings total
"""

# Key changes from single-release version:
releases = [f"R{i}" for i in range(1, 12)]  # All mini releases

datasets = load_hbn_for_challenge1_multi_release(
    data_dir=Path(args.data_dir),
    releases=releases,
    mini=True,
    seed=args.seed
)

# Rest is same as train_challenge1_NRMSE.py
```

**File 2:** `EEGMamba/train_challenge2_multi_release.py`
```python
"""
Challenge 2: Multi-Release, Multi-Task Training
Uses all available CCD + SyS data from R1-R11 mini releases
Target: 880 recordings total
"""

# Key changes:
releases = [f"R{i}" for i in range(1, 12)]
tasks = ["contrastChangeDetection", "symbolSearch"]

datasets = load_hbn_for_challenge2_multi_release(
    data_dir=Path(args.data_dir),
    releases=releases,
    tasks=tasks,
    mini=True,
    seed=args.seed
)

# Rest is same as train_challenge2_NRMSE.py
```

**Status:** ⏳ TO DO

#### Task 1.3: Verify Data Access (30 min)

```bash
# Test that we can load all mini releases
python test_multi_release_loading.py

# Expected output:
# Challenge 1: 657 CCD recordings loaded
# Challenge 2: 880 recordings (CCD+SyS) loaded
```

**Status:** ⏳ TO DO

#### Task 1.4: Run Quick Validation Test (1-2 hours)

**Purpose:** Ensure training works with multi-release data

```bash
# Quick 5-epoch test on Challenge 1
python EEGMamba/train_challenge1_multi_release.py \
    --data_dir data \
    --mini True \
    --batch_size 128 \
    --epochs 5 \
    --lr 1e-3 \
    --cuda 0

# Expected: Training completes without errors, loss decreases
```

**Status:** ⏳ TO DO

---

### Day 2: Challenge 1 Full Training (24 hours)

#### Task 2.1: Train Challenge 1 Model (12-18 hours)

**Command:**
```bash
python EEGMamba/train_challenge1_multi_release.py \
    --data_dir data \
    --mini True \
    --batch_size 128 \
    --epochs 100 \
    --lr 1e-3 \
    --weight_decay 1e-5 \
    --dropout 0.3 \
    --early_stopping_patience 25 \
    --cuda 0 \
    --save_dir checkpoints/challenge1_phase1 \
    --seed 2025
```

**Expected Training Time:** 12-18 hours
- 657 recordings
- 100 epochs max (likely early stop around 50-70)
- ~10-15 min per epoch estimated

**Target Metrics:**
- Val NRMSE < 0.8 (good)
- Test NRMSE < 0.8 (good)
- Val NRMSE < 0.65 (excellent)

**Monitoring:**
```bash
# Check progress
tail -f checkpoints/challenge1_phase1/training.log

# Expected to see:
# Epoch 1: Val NRMSE: 0.95
# Epoch 10: Val NRMSE: 0.85
# Epoch 30: Val NRMSE: 0.70
# Epoch 50: Val NRMSE: 0.62
# Best model saved!
```

**Status:** ⏳ TO DO

#### Task 2.2: Analyze Challenge 1 Results (1 hour)

**Actions:**
1. Load best model
2. Evaluate on test set
3. Generate predictions
4. Analyze error patterns
5. Document performance

**Key Questions:**
- Is Test NRMSE < 0.8? → Phase 1 successful for C1
- Is Test NRMSE < 0.65? → Excellent, may not need Phase 2
- Is Test NRMSE > 0.8? → Definitely need Phase 2 enhancement

**Status:** ⏳ TO DO

---

### Day 3: Challenge 2 Full Training (24 hours)

#### Task 3.1: Train Challenge 2 Model (12-18 hours)

**Command:**
```bash
python EEGMamba/train_challenge2_multi_release.py \
    --data_dir data \
    --mini True \
    --batch_size 128 \
    --epochs 50 \
    --lr 2e-3 \
    --weight_decay 1e-5 \
    --dropout 0.3 \
    --early_stopping_patience 25 \
    --cuda 0 \
    --save_dir checkpoints/challenge2_phase1 \
    --seed 2025
```

**Expected Training Time:** 12-18 hours
- 880 recordings (CCD + SyS)
- 50 epochs max
- ~15-20 min per epoch estimated

**Target Metrics:**
- Val NRMSE < 0.8 (good)
- Test NRMSE < 0.8 (good)
- Val NRMSE < 0.65 (excellent)

**Status:** ⏳ TO DO

#### Task 3.2: Analyze Challenge 2 Results (1 hour)

**Actions:**
1. Load best model
2. Evaluate on test set
3. Generate predictions
4. Analyze per-task performance
5. Document performance

**Key Questions:**
- Is Test NRMSE < 0.8? → Phase 1 successful for C2
- Is Test NRMSE < 0.65? → Excellent, may not need Phase 2
- How does it perform on CCD vs SyS separately?

**Status:** ⏳ TO DO

---

### Day 3 (cont.): Phase 1 Completion & Decision (4-6 hours)

#### Task 3.3: Calculate Final Weighted Score (30 min)

**Formula:**
```python
final_score = 0.30 * nrmse_c1 + 0.70 * nrmse_c2
```

**Decision Matrix:**
| C1 NRMSE | C2 NRMSE | Final Score | Decision |
|----------|----------|-------------|----------|
| 0.60 | 0.65 | 0.635 | ✅ Excellent! Stop here |
| 0.70 | 0.75 | 0.735 | ✅ Good! Probably stop |
| 0.75 | 0.80 | 0.785 | ⚠️ OK, consider Phase 2 |
| 0.80 | 0.85 | 0.835 | ⚠️ Proceed to Phase 2 |
| > 0.85 | > 0.85 | > 0.85 | ❌ Must do Phase 2 |

**Status:** ⏳ TO DO

#### Task 3.4: Create Submission Package (2-3 hours)

**Files to prepare:**
1. `submission/models/weights_challenge_1.pt` - Trained C1 model
2. `submission/models/weights_challenge_2.pt` - Trained C2 model
3. `submission/predict_challenge1.py` - Inference script for C1
4. `submission/predict_challenge2.py` - Inference script for C2
5. `submission/requirements.txt` - Dependencies
6. `submission/README.md` - Usage instructions

**Test submission locally:**
```bash
# Test Challenge 1 predictions
python submission/predict_challenge1.py \
    --input_data test_data/challenge1/ \
    --output submission/challenge1_predictions.csv

# Test Challenge 2 predictions
python submission/predict_challenge2.py \
    --input_data test_data/challenge2/ \
    --output submission/challenge2_predictions.csv
```

**Status:** ⏳ TO DO

#### Task 3.5: Document Phase 1 Results (1 hour)

**Create:** `PHASE1_RESULTS.md`

**Contents:**
- Final test NRMSE for C1
- Final test NRMSE for C2
- Weighted final score
- Training curves
- Error analysis
- Decision on Phase 2 (proceed or stop)

**Status:** ⏳ TO DO

---

## 🚀 Phase 2: Enhancement (Optional, Days 4-7)

**Trigger Condition:** If Phase 1 final score > 0.75 or if we want to maximize performance

### Phase 2A: Data Acquisition (Day 4)

#### Task 4.1: Check Full Release Availability (1 hour)

```python
# Create check_full_releases.py
from eegdash.dataset import EEGChallengeDataset

releases = [f"R{i}" for i in range(1, 12)]
tasks = ["restingState", "surroundSuppression", "movieWatching",
         "sequenceLearning", "contrastChangeDetection", "symbolSearch"]

for release in releases:
    for task in tasks:
        try:
            dataset = EEGChallengeDataset(
                release=release,
                task=task,
                mini=False  # FULL release
            )
            if len(dataset.datasets) > 0:
                print(f"✅ {release}/{task}: {len(dataset.datasets)} recordings")
        except:
            print(f"❌ {release}/{task}: Not available")
```

**Status:** ⏳ TO DO (if Phase 2 triggered)

#### Task 4.2: Download Selected Full Releases (Variable time)

**Strategy:** Download only releases that have passive tasks

```bash
# Start downloads
python download_full_release.py --release R1
python download_full_release.py --release R2
# ... continue based on availability check
```

**Estimated time:** 2-8 hours depending on connection

**Status:** ⏳ TO DO (if Phase 2 triggered)

### Phase 2B: Enhanced Training (Days 5-7)

#### Task 5.1: Pretrain Challenge 1 on Passive Tasks (1-2 days)

**Step 1:** Load passive task data (RS, SuS, MW)
**Step 2:** Pretrain EEGMamba backbone (50-100 epochs)
**Step 3:** Fine-tune on CCD (50 epochs)
**Step 4:** Evaluate

**Expected improvement:** 0.10-0.20 reduction in NRMSE

**Status:** ⏳ TO DO (if Phase 2 triggered)

#### Task 5.2: Retrain Challenge 2 on All Tasks (1-2 days)

**Step 1:** Load all available tasks (6+)
**Step 2:** Train multi-task model (50-100 epochs)
**Step 3:** Evaluate

**Expected improvement:** 0.10-0.20 reduction in NRMSE

**Status:** ⏳ TO DO (if Phase 2 triggered)

#### Task 5.3: Create Enhanced Submission (1 day)

Same process as Phase 1, but with improved models

**Status:** ⏳ TO DO (if Phase 2 triggered)

---

## 📊 Success Criteria

### Phase 1 Success Criteria (Must Achieve)

✅ **Training Completes:**
- Challenge 1 training finishes without errors
- Challenge 2 training finishes without errors

✅ **Reasonable Performance:**
- Challenge 1: Test NRMSE < 1.0 (better than baseline)
- Challenge 2: Test NRMSE < 1.0 (better than baseline)

✅ **Submission Ready:**
- Inference scripts work
- Predictions in correct format
- All required files present

### Phase 1 Target Performance (Nice to Have)

🎯 **Good Performance:**
- Challenge 1: Test NRMSE < 0.8
- Challenge 2: Test NRMSE < 0.8
- Final Score: < 0.80

🎯 **Excellent Performance:**
- Challenge 1: Test NRMSE < 0.65
- Challenge 2: Test NRMSE < 0.65
- Final Score: < 0.655

### Phase 2 Success Criteria (If Triggered)

✅ **Improvement:**
- Challenge 1 NRMSE improves by ≥0.05
- Challenge 2 NRMSE improves by ≥0.05
- Final Score improves by ≥0.05

---

## ⏱️ Timeline & Milestones

### Day 1: Setup & Validation
- **Hour 0-4:** Update code (data loading, training scripts)
- **Hour 4-6:** Validation testing (5-epoch test runs)
- **Milestone:** Multi-release loading works ✅

### Day 2: Challenge 1 Training
- **Hour 0-18:** Train Challenge 1 (100 epochs)
- **Hour 18-20:** Analyze results
- **Hour 20-24:** Buffer/fixes if needed
- **Milestone:** Challenge 1 trained ✅

### Day 3: Challenge 2 & Submission
- **Hour 0-18:** Train Challenge 2 (50 epochs)
- **Hour 18-20:** Analyze results
- **Hour 20-22:** Calculate final score & decide on Phase 2
- **Hour 22-24:** Create submission package
- **Milestone:** Phase 1 complete, submission ready ✅

### Day 4-7: Phase 2 (If Needed)
- **Day 4:** Download full releases
- **Day 5-6:** Retrain both challenges
- **Day 7:** Enhanced submission
- **Milestone:** Improved submission ✅

---

## 🔧 Technical Details

### Data Configuration

**Phase 1:**
```python
PHASE1_CONFIG = {
    "challenge1": {
        "releases": ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "R9", "R10", "R11"],
        "tasks": ["contrastChangeDetection"],
        "mini": True,
        "expected_recordings": 657,
        "expected_subjects": ~219
    },
    "challenge2": {
        "releases": ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "R9", "R10", "R11"],
        "tasks": ["contrastChangeDetection", "symbolSearch"],
        "mini": True,
        "expected_recordings": 880,
        "expected_subjects": ~220
    }
}
```

**Phase 2 (if triggered):**
```python
PHASE2_CONFIG = {
    "challenge1": {
        "pretrain_tasks": ["restingState", "surroundSuppression", "movieWatching"],
        "finetune_task": "contrastChangeDetection",
        "mini": False,
        "releases": ["R1", "R2", ...]  # Based on availability check
    },
    "challenge2": {
        "tasks": ["contrastChangeDetection", "symbolSearch", "sequenceLearning",
                  "restingState", "surroundSuppression", "movieWatching"],
        "mini": False,
        "releases": ["R1", "R2", ...]  # All available
    }
}
```

### Model Architecture

**Both Challenges:**
- Base: EEGMamba (state-space model)
- Channels: 129
- Sampling rate: 100 Hz
- Window: 2 seconds (200 time points)
- d_model: 200
- n_layers: 12
- Dropout: 0.3

**Challenge 1 Head:**
- Task: Regression (response time)
- Output: 1 value (continuous)

**Challenge 2 Head:**
- Task: Regression (P-factor)
- Output: 1 value (continuous)

### Training Configuration

**Challenge 1:**
```python
CHALLENGE1_CONFIG = {
    "epochs": 100,
    "batch_size": 128,
    "lr": 1e-3,
    "weight_decay": 1e-5,
    "optimizer": "AdamW",
    "scheduler": "CosineAnnealingLR",
    "criterion": "MSELoss",
    "early_stopping_patience": 25,
    "metric": "NRMSE"
}
```

**Challenge 2:**
```python
CHALLENGE2_CONFIG = {
    "epochs": 50,
    "batch_size": 128,
    "lr": 2e-3,
    "weight_decay": 1e-5,
    "optimizer": "AdamW",
    "scheduler": "CosineAnnealingLR",
    "criterion": "MSELoss",
    "early_stopping_patience": 25,
    "metric": "NRMSE"
}
```

---

## 📁 File Structure

```
EEGMultiTask/
├── HYBRID_STRATEGY_PLAN.md              # This file
├── PHASE1_RESULTS.md                    # Created after Phase 1
├── PHASE2_RESULTS.md                    # Created if Phase 2 runs
├── data/
│   ├── R1_mini/                         # Downloaded
│   ├── R2_mini/                         # Downloaded
│   ├── ...
│   ├── R11_mini/                        # Downloaded
│   └── mapping_test/                    # From availability test
├── EEGMamba/
│   ├── preprocessing/
│   │   └── preprocessing_hbn.py         # Updated with multi-release functions
│   ├── train_challenge1_multi_release.py  # New
│   ├── train_challenge2_multi_release.py  # New
│   └── models/
│       ├── model_for_challenge1.py      # Existing
│       └── model_for_challenge2.py      # Existing
├── checkpoints/
│   ├── challenge1_phase1/
│   │   ├── weights_challenge_1.pt       # Best C1 model
│   │   └── training.log
│   └── challenge2_phase1/
│       ├── weights_challenge_2.pt       # Best C2 model
│       └── training.log
└── submission/
    ├── models/
    │   ├── weights_challenge_1.pt       # Copy of best
    │   └── weights_challenge_2.pt       # Copy of best
    ├── predict_challenge1.py
    ├── predict_challenge2.py
    ├── requirements.txt
    └── README.md
```

---

## 🚨 Risk Management

### Known Risks & Mitigations

**Risk 1: Multi-release loading fails**
- Mitigation: Validate with 5-epoch test before full training
- Fallback: Use single best release (R5)

**Risk 2: Out of memory with 880 recordings**
- Mitigation: Reduce batch size to 64 or 32
- Fallback: Train on subset of releases

**Risk 3: Training doesn't converge**
- Mitigation: Monitor training curves, adjust hyperparameters
- Fallback: Use simpler model architecture

**Risk 4: Test NRMSE > 1.0 (worse than baseline)**
- Mitigation: Debug data loading, check for bugs
- Fallback: Go directly to Phase 2

**Risk 5: Phase 2 downloads take too long**
- Mitigation: Parallel downloads, use cloud VM with fast connection
- Fallback: Download only most important releases

---

## ✅ Checklist: Phase 1 Execution

### Pre-Training Setup
- [ ] Update `preprocessing_hbn.py` with multi-release functions
- [ ] Create `train_challenge1_multi_release.py`
- [ ] Create `train_challenge2_multi_release.py`
- [ ] Test multi-release loading (5-epoch validation)
- [ ] Verify 657 CCD recordings loadable
- [ ] Verify 880 CCD+SyS recordings loadable

### Challenge 1 Training
- [ ] Start Challenge 1 training (100 epochs)
- [ ] Monitor training progress
- [ ] Training completes without errors
- [ ] Best model saved
- [ ] Test NRMSE calculated
- [ ] Results documented

### Challenge 2 Training
- [ ] Start Challenge 2 training (50 epochs)
- [ ] Monitor training progress
- [ ] Training completes without errors
- [ ] Best model saved
- [ ] Test NRMSE calculated
- [ ] Results documented

### Submission Creation
- [ ] Calculate final weighted score
- [ ] Decide on Phase 2 (yes/no)
- [ ] Create submission directory structure
- [ ] Copy trained models
- [ ] Write inference scripts
- [ ] Test inference locally
- [ ] Package submission
- [ ] Document everything in `PHASE1_RESULTS.md`

### Phase 1 Complete
- [ ] Submission ready
- [ ] Performance documented
- [ ] Decision made on Phase 2

---

## 📞 Quick Reference

### Key Commands

**Test multi-release loading:**
```bash
python test_multi_release_loading.py
```

**Train Challenge 1:**
```bash
python EEGMamba/train_challenge1_multi_release.py --data_dir data --mini True --epochs 100 --cuda 0
```

**Train Challenge 2:**
```bash
python EEGMamba/train_challenge2_multi_release.py --data_dir data --mini True --epochs 50 --cuda 0
```

**Monitor training:**
```bash
tail -f checkpoints/challenge1_phase1/training.log
watch -n 5 'ls -lh checkpoints/challenge1_phase1/'
```

### Key Metrics

**NRMSE Formula:**
```python
nrmse = rmse(y_true, y_pred) / std(y_true)
```

**Final Score:**
```python
final_score = 0.30 * nrmse_c1 + 0.70 * nrmse_c2
```

**Success Thresholds:**
- < 0.655: Excellent
- < 0.80: Good
- < 1.0: Better than baseline
- ≥ 1.0: Need debugging

---

## 🎯 Next Immediate Steps

1. **Update preprocessing_hbn.py** with multi-release functions
2. **Create training scripts** for multi-release
3. **Run 5-epoch validation** to test setup
4. **Start Challenge 1 training** (overnight)
5. **Monitor and iterate**

---

**Status:** READY TO EXECUTE
**Last Updated:** October 1, 2025
**Current Phase:** Phase 1 - Day 1 (Setup)
