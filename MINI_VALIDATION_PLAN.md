# Mini Release Validation Plan

## 🎯 Smart Strategy: Validate on Mini Releases First!

You're absolutely right - we should test on ALL mini releases before committing to full dataset downloads and long training runs. This will help us:

1. ✅ Validate the pipeline works for all tasks
2. ✅ Identify any task-specific issues early
3. ✅ Understand which tasks/releases are most useful
4. ✅ Debug quickly with smaller datasets
5. ✅ Estimate full training time accurately

## 📊 Available Tasks in HBN-EEG Dataset

Based on the competition data, there are **6 main tasks** across multiple releases:

### Passive Tasks (Good for pretraining Challenge 1):
1. **RestingState** (RS) - Eyes open/closed resting
2. **SurroundSuppression** (SuS) - Visual surround suppression
3. **Movie Watching** (MW) - Various movies:
   - DespicableMe
   - DiaryOfAWimpyKid
   - ThePresent

### Active Tasks (Target tasks):
4. **ContrastChangeDetection** (CCD) - Challenge 1 target
5. **SequenceLearning** (SL) - 6-target and 8-target versions
6. **SymbolSearch** (SyS) - Symbol matching task

## 🗺️ Mini Release Mapping

Based on starter kit code and competition info:

| Release | Task | Purpose | Mini Name |
|---------|------|---------|-----------|
| R5 | ContrastChangeDetection | Challenge 1 target | R5_mini_L100_bdf |
| R1 | RestingState (likely) | Pretraining | R1_mini_L100_bdf ✅ (you have this) |
| R2-R11 | Other tasks | Additional data | Need to identify |

**Note:** The exact task-to-release mapping needs verification by downloading or checking documentation.

## 📋 Validation Plan

### Phase 1: Inventory Check (10 minutes)
```bash
# List what mini releases exist
# Try via website or check available downloads
```

**Action:** Check which mini releases are actually available for download

### Phase 2: Challenge 1 Mini Validation (2-3 hours per task)

Test Challenge 1 training on these mini releases:

#### 2.1 Test on CCD (R5_mini) - PRIMARY TARGET
```python
# In Colab
python train_challenge1.py \
    --data_dir ../data \
    --release R5 \
    --mini True \
    --batch_size 128 \
    --epochs 50 \
    --cuda 0
```

**Expected:** Should work (similar to R1_mini that succeeded)
**Validation:**
- ✅ Data loads correctly
- ✅ Model trains without errors
- ✅ Val RMSE < 0.5
- ✅ No shape mismatches

#### 2.2 Test Pretraining on Passive Tasks (if available)
If we can access mini releases for passive tasks:

```python
# Test on RestingState (R1_mini) - You already have this!
python train_challenge1.py \
    --data_dir ../data \
    --release R1 \
    --mini True \
    --batch_size 128 \
    --epochs 30 \
    --cuda 0
```

**Expected:** May need code adjustments for passive tasks
**Validation:**
- Check if passive tasks have "response time" labels
- May need different preprocessing
- Could use as unsupervised pretraining

#### 2.3 Test on Other Active Tasks (if useful)
```python
# Test on SequenceLearning or SymbolSearch if available
# These could provide additional training data
```

### Phase 3: Challenge 2 Mini Validation (2-3 hours)

Challenge 2 predicts P-factor from **all tasks**, so test multi-task loading:

```python
# Test Challenge 2 on mini releases
python train_challenge2.py \
    --data_dir ../data \
    --releases R5 \  # Can add more: R1,R2,R5
    --mini True \
    --batch_size 128 \
    --epochs 50 \
    --cuda 0
```

**Validation:**
- ✅ Multiple releases load correctly
- ✅ P-factor labels exist for all subjects
- ✅ Model trains on mixed tasks
- ✅ MAE metric calculates correctly

### Phase 4: Identify Issues (Variable time)

Common issues to check:

1. **Missing labels:**
   - Some tasks may not have response time
   - Some subjects may not have P-factor

2. **Task-specific preprocessing:**
   - Event markers differ by task
   - Windowing strategies may need adjustment

3. **Data format differences:**
   - Channel names consistent?
   - Sampling rate consistent?
   - Annotation format consistent?

4. **Memory issues:**
   - Even mini releases might be large
   - May need smaller batch sizes

### Phase 5: Create Multi-Task Training Strategy (1 hour)

Based on mini validation, decide:

#### For Challenge 1:
- **Option A:** Train only on CCD (simplest)
- **Option B:** Pretrain on passive tasks, fine-tune on CCD (recommended by competition)
- **Option C:** Multi-task learning on all active tasks

#### For Challenge 2:
- **Use all available tasks** (as recommended)
- Balance between tasks if needed
- Check if certain tasks are more predictive

## 🚀 Immediate Action Items

### Step 1: Check What You Can Download (Now)
Since AWS S3 access is denied, try alternative download methods:

```python
# Method 1: Use EEGDash to auto-download (recommended)
from eegdash.dataset import EEGChallengeDataset

# This should auto-download R5_mini
dataset = EEGChallengeDataset(
    task="contrastChangeDetection",
    release="R5",
    cache_dir="data",
    mini=True
)
```

```python
# Method 2: Try different tasks
tasks_to_test = [
    "restingState",
    "contrastChangeDetection",
    "surroundSuppression",
    "movieWatching",
    "sequenceLearning",
    "symbolSearch"
]

for task in tasks_to_test:
    try:
        dataset = EEGChallengeDataset(
            task=task,
            release="R5",
            cache_dir=f"data/{task}",
            mini=True
        )
        print(f"✅ {task}: {len(dataset.datasets)} recordings")
    except Exception as e:
        print(f"❌ {task}: {e}")
```

### Step 2: Create Mini Test Script (15 minutes)

Create `test_mini_releases.py`:

```python
"""Test all mini releases to validate pipeline."""
import sys
from pathlib import Path
sys.path.append('EEGMamba')

from eegdash.dataset import EEGChallengeDataset

# Test configuration
TASKS = [
    "contrastChangeDetection",  # Challenge 1 target
    "restingState",             # Pretraining
    "surroundSuppression",      # Pretraining
    "sequenceLearning",         # Additional active
    "symbolSearch",             # Additional active
]

RELEASE = "R5"
DATA_DIR = Path("data")

def test_task(task_name, release="R5", mini=True):
    """Test if a task can be loaded."""
    try:
        dataset = EEGChallengeDataset(
            task=task_name,
            release=release,
            cache_dir=DATA_DIR / task_name,
            mini=mini
        )

        print(f"\n✅ SUCCESS: {task_name}")
        print(f"   - Recordings: {len(dataset.datasets)}")
        print(f"   - Subjects: {len(set([d.description['subject'] for d in dataset.datasets]))}")

        # Get first recording
        raw = dataset.datasets[0].raw
        print(f"   - Channels: {len(raw.ch_names)}")
        print(f"   - Duration: {raw.times[-1]:.1f}s")
        print(f"   - Sfreq: {raw.info['sfreq']}Hz")

        return True

    except Exception as e:
        print(f"\n❌ FAILED: {task_name}")
        print(f"   Error: {e}")
        return False

if __name__ == "__main__":
    print("="*60)
    print("Testing Mini Release Downloads")
    print("="*60)

    results = {}
    for task in TASKS:
        results[task] = test_task(task, release=RELEASE, mini=True)

    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)

    success = [k for k, v in results.items() if v]
    failed = [k for k, v in results.items() if not v]

    print(f"✅ Successful: {len(success)}/{len(TASKS)}")
    for task in success:
        print(f"   - {task}")

    if failed:
        print(f"\n❌ Failed: {len(failed)}/{len(TASKS)}")
        for task in failed:
            print(f"   - {task}")
```

### Step 3: Run Mini Tests on Colab (2-3 hours)

Upload to Colab and run:

```python
# In Colab notebook
!git clone <your-repo> EEGMultiTask
%cd EEGMultiTask

# Install dependencies
!pip install braindecode eegdash mne

# Test all mini releases
!python test_mini_releases.py

# If successful, test training on each
!python EEGMamba/train_challenge1.py --release R5 --mini True --epochs 10
```

### Step 4: Document Findings (30 minutes)

Create `MINI_TEST_RESULTS.md` with:
- Which tasks/releases are available
- Which ones load successfully
- Any preprocessing differences
- Performance on each task (even 10 epochs gives signal)

### Step 5: Refine Training Strategy (1 hour)

Based on results, update training scripts for:
- Multi-task pretraining if useful
- Task-specific preprocessing if needed
- Combined dataset loading for Challenge 2

## 📊 Success Criteria for Mini Validation

Before moving to full datasets, verify:

### Challenge 1:
- ✅ CCD mini trains successfully (primary)
- ✅ Can load passive tasks if using for pretraining
- ✅ RMSE on mini < 0.5 (should match your R1 success)
- ✅ Code generalizes across tasks

### Challenge 2:
- ✅ Can load multiple releases
- ✅ P-factor labels exist
- ✅ Model trains on combined data
- ✅ MAE metric works

### Infrastructure:
- ✅ Colab pipeline reliable
- ✅ Data download method works
- ✅ Training time per epoch known
- ✅ Memory usage acceptable

## 🎯 Decision Tree After Validation

```
Mini validation successful?
├─ YES → Download full R5 datasets
│  ├─ Train Challenge 1 (8 hours)
│  ├─ Train Challenge 2 (6 hours)
│  └─ Submit
│
└─ NO → Debug issues on mini
   ├─ Fix data loading
   ├─ Fix preprocessing
   ├─ Fix model code
   └─ Re-test until successful
```

## 💰 Cost Estimate

### Mini Validation Phase:
- Download mini releases: Free (via EEGDash)
- Test training (10 epochs × 5 tasks): ~2 hours on Colab
- **Cost: Free tier or $0**

### If Validation Succeeds:
- Proceed to full training
- Total: ~15 hours GPU time
- **Cost: $10 Colab Pro**

## 📝 Checklist

Use this as you go:

- [ ] Test R5_mini CCD download
- [ ] Test other mini releases download
- [ ] Run 10-epoch test on CCD mini
- [ ] Run 10-epoch test on other tasks
- [ ] Test Challenge 2 multi-task loading
- [ ] Document which releases work
- [ ] Identify any code changes needed
- [ ] Create final training strategy
- [ ] Proceed to full training

## 🚦 Recommended First Action RIGHT NOW

Run this locally to test EEGDash downloads:

```bash
cd /Users/ajithsenthil/Desktop/EEGMultiTask

# Activate your venv
source venv/bin/activate

# Create test script
python test_mini_releases.py
```

This will tell you:
1. Which mini releases you can access
2. Which tasks are available
3. If there are any immediate blockers

**Estimated time: 30-60 minutes for downloads + testing**

Then based on results, decide whether to proceed to Colab for mini training tests!
