# 🎯 Complete Google Colab Walkthrough - From Zip to Competition Win

**Everything you need to run the entire experiment pipeline in Google Colab**

**Starting point:** Codebase in a zip file on Google Drive
**End goal:** Competition submission with winning results

**Estimated total time:** 7-10 days (mostly automatic)
**Your active time:** ~3-4 hours total
**Cost:** $10-20 (Colab Pro recommended)

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Phase 1: Setup (30 minutes)](#phase-1-setup)
3. [Phase 2: Quick Test (6-12 hours automatic)](#phase-2-quick-test)
4. [Phase 3: Full Training (2-3 days automatic)](#phase-3-full-training)
5. [Phase 4: Create Submission (1 hour)](#phase-4-create-submission)
6. [Phase 5: Submit to Competition (30 minutes)](#phase-5-submit-to-competition)
7. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### What You Need

✅ **Google Account** with Google Drive
✅ **Your code** (zip file) on Google Drive
✅ **Your data** on Google Drive
✅ **Colab Pro** ($10/month) - Highly recommended for GPU priority

### Data Organization

Your Google Drive should have this structure:

```
Google Drive/
└── EEG_Challenge/
    ├── code/
    │   └── EEGMultiTask.zip    ← Your codebase
    └── data/
        ├── R1_mini/
        ├── R2_mini/
        ├── R3_mini/
        └── ... (all your data releases)
```

**Don't have this yet?** Follow [Initial Upload Steps](#initial-upload-steps) below.

---

## Initial Upload Steps

**If you haven't uploaded to Google Drive yet:**

### Step 1: Compress Your Code (5 minutes)

On your local Mac:

```bash
cd ~/Desktop
zip -r EEGMultiTask.zip EEGMultiTask/

# Verify zip was created
ls -lh EEGMultiTask.zip
# Should see file size (probably 50-100 MB)
```

### Step 2: Upload to Google Drive (10-30 minutes)

1. Open Google Drive in browser: https://drive.google.com
2. Create folder structure:
   - Click "New" → "Folder" → Name: `EEG_Challenge`
   - Inside `EEG_Challenge`, create two folders: `code` and `data`
3. Upload code:
   - Go into `code/` folder
   - Click "New" → "File upload"
   - Select `EEGMultiTask.zip`
   - Wait for upload to complete
4. Upload data:
   - Go into `data/` folder
   - Upload all your data releases (R1_mini, R2_mini, etc.)
   - **This may take 30-60 minutes** depending on data size

**Verification:** Check that you can see:
- `EEG_Challenge/code/EEGMultiTask.zip`
- `EEG_Challenge/data/R1_mini/`, `R2_mini/`, etc.

---

## Phase 1: Setup (30 minutes)

### Step 1.1: Subscribe to Colab Pro (5 minutes)

**Why?** Priority GPU access, longer runtimes, more RAM

1. Go to: https://colab.research.google.com
2. Click "Upgrade" or go to https://colab.research.google.com/signup
3. Subscribe to Colab Pro ($10/month)
4. ✅ You now have priority GPU access!

**Can I use free tier?** Yes, but:
- ⚠️ May wait hours for GPU
- ⚠️ 12-hour session limit
- ⚠️ May disconnect randomly

### Step 1.2: Create New Colab Notebook (10 minutes)

1. In Google Drive, go to `EEG_Challenge/`
2. Right-click → "More" → "Google Colaboratory"
3. A new notebook opens
4. Rename it: "EEG_Competition_Pipeline"
5. Set GPU runtime:
   - Click "Runtime" → "Change runtime type"
   - Hardware accelerator: **GPU**
   - GPU type: **T4** (or V100 if available)
   - Click "Save"

### Step 1.3: Copy Notebook Code (15 minutes)

**Important:** The codebase already includes a ready-to-use notebook!

**Option A (Recommended):** Extract and use the included notebook

In a new cell in Colab:

```python
# Mount Google Drive
from google.colab import drive
drive.mount('/content/drive')

# Extract the zip file
!unzip -q /content/drive/MyDrive/EEG_Challenge/code/EEGMultiTask.zip -d /content/

# List what was extracted
!ls -la /content/EEGMultiTask/

# Now open the included notebook
print("\n✅ Code extracted!")
print("\n📓 Now open this file in Colab:")
print("   /content/drive/MyDrive/EEG_Challenge/code/EEGMultiTask/EEG_Ablation_Colab.ipynb")
```

Run this cell, then:

1. In Google Drive, navigate to `EEG_Challenge/code/`
2. Unzip `EEGMultiTask.zip` (right-click → Extract)
3. Open `EEGMultiTask/EEG_Ablation_Colab.ipynb` with Google Colab
4. ✅ **Use this notebook for everything below!**

**Option B:** Copy the notebook cells manually (see [Manual Setup](#manual-setup))

---

## Phase 2: Quick Test (6-12 hours automatic)

**Goal:** Test augmentation strategies to find the best one

**Time:** 6-12 hours (automatic - you can close laptop)

**What happens:** Trains 5 different augmentation configs, finds the best

### Step 2.1: Configure the Notebook (2 minutes)

In `EEG_Ablation_Colab.ipynb`, find **Cell 2** (Configuration):

```python
# ========================================
# CONFIGURATION - EDIT THESE
# ========================================

# Ablation mode
ABLATION_MODE = 'quick'  # ← Keep as 'quick' for now

# Challenge to run
CHALLENGE = '1'  # ← Start with Challenge 1

# Google Drive paths
DRIVE_ROOT = '/content/drive/MyDrive/EEG_Challenge'
DATA_DIR = f'{DRIVE_ROOT}/data'
CODE_DIR = f'{DRIVE_ROOT}/code/EEGMultiTask'
RESULTS_BACKUP = f'{DRIVE_ROOT}/ablation_results'

# Training parameters
EPOCHS_C1 = 20  # Quick test
EPOCHS_C2 = 10  # Quick test
BATCH_SIZE = 128
USE_MINI = True  # Use mini dataset

print(f"✅ Configuration set!")
```

**Verify these paths match your Drive structure!**

### Step 2.2: Run All Cells (1 minute)

1. Click "Runtime" → "Run all"
2. If prompted, authorize access to Google Drive
3. ✅ Notebook starts running automatically!

**What you'll see:**

```
🎮 GPU Available: True
   Device: Tesla T4
   Memory: 15.0 GB

✅ Code copied to Colab
✅ Dependencies installed
✅ Data verified

🚀 Starting automated ablation study...
⏰ Estimated time: Quick mode: ~6-12 hours

Experiment 1/5: baseline
...
```

### Step 2.3: Monitor Progress (Optional)

The notebook will run for 6-12 hours. You can:

**Option A:** Close laptop and check later
- Results auto-save to Google Drive
- Checkpoints allow resuming if disconnected

**Option B:** Check progress occasionally
- Scroll to bottom to see current experiment
- Look for "Experiment X/5" messages

**Option C:** Get email alerts

Add this cell at the end:

```python
# Email notification when done (optional)
from google.colab import auth
auth.authenticate_user()

# Send email using Gmail API (requires setup)
# Or use simple webhook service
```

### Step 2.4: Check Results (5 minutes)

**After 6-12 hours, check the results:**

1. Scroll to the bottom of the notebook
2. Look for "🏆 TOP 5 CONFIGURATIONS"
3. Note the best configuration

**Example output:**

```
🏆 TOP 5 CONFIGURATIONS

1. aug_recommended
   NRMSE: 0.623
   Config: aug=recommended

2. aug_medium
   NRMSE: 0.641
   Config: aug=medium

...

🎯 RECOMMENDED FOR FINAL TRAINING: aug_recommended
   Test NRMSE: 0.623
```

**What this means:**
- Baseline NRMSE: ~0.70
- Best config NRMSE: ~0.62
- **Improvement: ~11% better!** ✅

### Step 2.5: Backup Results (2 minutes)

Results are auto-saved to Google Drive at:
```
EEG_Challenge/ablation_results/ablation_results_c1_quick/
```

Verify:

```python
# In Colab
!ls -lh /content/drive/MyDrive/EEG_Challenge/ablation_results/

# Should see:
# - summary.csv
# - summary_report.txt
# - Individual experiment folders
```

### Step 2.6: Repeat for Challenge 2 (6-12 hours)

**Edit Cell 2 configuration:**

```python
CHALLENGE = '2'  # ← Change from '1' to '2'
```

**Run all cells again:**
- Runtime → Run all
- Another 6-12 hours automatic
- Results save to `ablation_results_c2_quick/`

---

## Phase 3: Full Training (2-3 days automatic)

**Goal:** Train final production models with best configuration

**Time:** 2-3 days (automatic)

**What happens:** Trains full models (100 epochs C1, 50 epochs C2)

### Step 3.1: Create Training Notebook

**Option A:** Add cells to existing notebook

At the bottom of `EEG_Ablation_Colab.ipynb`, add:

```python
# ========================================
# FINAL TRAINING - Challenge 1
# ========================================

# Based on ablation results, use best augmentation
BEST_AUG_C1 = 'recommended'  # ← From ablation results

print(f"🎯 Training final Challenge 1 model...")
print(f"   Augmentation: {BEST_AUG_C1}")
print(f"   Epochs: 100")
print(f"   This will take ~12-18 hours")

!python EEGMamba/train_challenge1_multi_release.py \
  --data_dir /content/drive/MyDrive/EEG_Challenge/data \
  --mini False \
  --batch_size 128 \
  --epochs 100 \
  --lr 1e-3 \
  --cuda 0 \
  --augmentation {BEST_AUG_C1} \
  --experiment_name final_c1 \
  --save_dir /content/drive/MyDrive/EEG_Challenge/final_models/challenge1

print("✅ Challenge 1 training complete!")
```

```python
# ========================================
# FINAL TRAINING - Challenge 2
# ========================================

BEST_AUG_C2 = 'recommended'  # ← From ablation results

print(f"🎯 Training final Challenge 2 model...")
print(f"   Augmentation: {BEST_AUG_C2}")
print(f"   Epochs: 50")
print(f"   This will take ~12-18 hours")

!python EEGMamba/train_challenge2_multi_release.py \
  --data_dir /content/drive/MyDrive/EEG_Challenge/data \
  --mini False \
  --batch_size 128 \
  --epochs 50 \
  --lr 2e-3 \
  --cuda 0 \
  --augmentation {BEST_AUG_C2} \
  --experiment_name final_c2 \
  --save_dir /content/drive/MyDrive/EEG_Challenge/final_models/challenge2

print("✅ Challenge 2 training complete!")
```

**Option B:** Create separate training notebook

1. New Colab notebook: "EEG_Final_Training"
2. Copy setup cells from ablation notebook
3. Add training cells above
4. Run sequentially

### Step 3.2: Run Final Training

1. Run the training cells
2. **Monitor first 30 minutes** to ensure no errors
3. If running smoothly, let it run overnight
4. Check back in 12-18 hours

**Keep Colab Connected:**

Add this cell at the top to prevent disconnection:

```python
# Keep Colab alive (run this in a separate cell)
import time
from IPython.display import display, Javascript

def keep_alive():
    while True:
        display(Javascript('console.log("keep alive")'))
        time.sleep(60)

# Run in background
import threading
thread = threading.Thread(target=keep_alive)
thread.daemon = True
thread.start()

print("🔄 Keep-alive thread started")
```

**Or use this simpler approach:**

```python
# Click this every few hours to keep connected
from google.colab import output
output.eval_js('new Audio("https://upload.wikimedia.org/wikipedia/commons/0/05/Beep-09.ogg").play()')
```

### Step 3.3: Verify Training Results

**After training completes (~1-2 days):**

```python
# Check Challenge 1 results
!ls -lh /content/drive/MyDrive/EEG_Challenge/final_models/challenge1/

# Should see:
# - weights_challenge_1.pt (the trained model)
# - Training logs

# Check Challenge 2 results
!ls -lh /content/drive/MyDrive/EEG_Challenge/final_models/challenge2/

# Should see:
# - weights_challenge_2.pt
# - Training logs
```

**Load and verify models:**

```python
import torch

# Test loading Challenge 1 model
model_c1 = torch.load('/content/drive/MyDrive/EEG_Challenge/final_models/challenge1/weights_challenge_1.pt')
print(f"✅ Challenge 1 model loaded: {type(model_c1)}")

# Test loading Challenge 2 model
model_c2 = torch.load('/content/drive/MyDrive/EEG_Challenge/final_models/challenge2/weights_challenge_2.pt')
print(f"✅ Challenge 2 model loaded: {type(model_c2)}")
```

---

## Phase 4: Create Submission (1 hour)

### Step 4.1: Generate Predictions

Create new cells in Colab:

```python
# ========================================
# GENERATE PREDICTIONS - Challenge 1
# ========================================

print("🔮 Generating Challenge 1 predictions...")

!python EEGMamba/predict_challenge1.py \
  --model_path /content/drive/MyDrive/EEG_Challenge/final_models/challenge1/weights_challenge_1.pt \
  --data_dir /content/drive/MyDrive/EEG_Challenge/data \
  --output_file /content/drive/MyDrive/EEG_Challenge/submission/c1_predictions.csv

print("✅ Challenge 1 predictions saved")

# Verify predictions
!head /content/drive/MyDrive/EEG_Challenge/submission/c1_predictions.csv
```

```python
# ========================================
# GENERATE PREDICTIONS - Challenge 2
# ========================================

print("🔮 Generating Challenge 2 predictions...")

!python EEGMamba/predict_challenge2.py \
  --model_path /content/drive/MyDrive/EEG_Challenge/final_models/challenge2/weights_challenge_2.pt \
  --data_dir /content/drive/MyDrive/EEG_Challenge/data \
  --output_file /content/drive/MyDrive/EEG_Challenge/submission/c2_predictions.csv

print("✅ Challenge 2 predictions saved")

# Verify predictions
!head /content/drive/MyDrive/EEG_Challenge/submission/c2_predictions.csv
```

### Step 4.2: Package Submission

```python
# ========================================
# CREATE SUBMISSION PACKAGE
# ========================================

import os
import shutil

submission_dir = '/content/drive/MyDrive/EEG_Challenge/submission'
os.makedirs(submission_dir, exist_ok=True)

# Copy model weights
print("📦 Packaging submission...")

!cp /content/drive/MyDrive/EEG_Challenge/final_models/challenge1/weights_challenge_1.pt {submission_dir}/
!cp /content/drive/MyDrive/EEG_Challenge/final_models/challenge2/weights_challenge_2.pt {submission_dir}/

# Copy prediction scripts
!cp /content/EEGMultiTask/EEGMamba/predict_challenge1.py {submission_dir}/
!cp /content/EEGMultiTask/EEGMamba/predict_challenge2.py {submission_dir}/

# Copy any required model files
!cp -r /content/EEGMultiTask/EEGMamba/models {submission_dir}/
!cp -r /content/EEGMultiTask/EEGMamba/preprocessing {submission_dir}/

# List submission contents
print("\n📋 Submission package contents:")
!ls -lh {submission_dir}/

print("\n✅ Submission package ready!")
```

### Step 4.3: Create Submission Zip

```python
# Create zip file for submission
!cd /content/drive/MyDrive/EEG_Challenge/ && \
  zip -r submission.zip submission/

print("✅ submission.zip created")
print("\n📍 Location: /content/drive/MyDrive/EEG_Challenge/submission.zip")

# Verify zip
!unzip -l /content/drive/MyDrive/EEG_Challenge/submission.zip | head -20
```

### Step 4.4: Download Submission (Optional)

If you want a local backup:

```python
from google.colab import files

# Download the submission zip
files.download('/content/drive/MyDrive/EEG_Challenge/submission.zip')

print("📥 Download started in your browser")
```

---

## Phase 5: Submit to Competition (30 minutes)

### Step 5.1: Prepare Submission Information

Create a summary of your approach:

```python
# Generate submission readme
readme = """
# EEG Foundation Challenge Submission

## Team Information
- Team Name: [Your Team Name]
- Members: [Your Name]
- Affiliation: [Your Institution]

## Approach

### Challenge 1: Response Time Prediction
- Model: EEGMamba (Mamba-based architecture)
- Training data: 657 CCD recordings from R1-R11 mini releases
- Augmentation: Recommended (noise, scaling, temporal shift, channel dropout)
- Epochs: 100
- Batch size: 128
- Learning rate: 1e-3
- Best validation NRMSE: [INSERT FROM TRAINING]
- Test NRMSE: [INSERT FROM PREDICTION]

### Challenge 2: P-Factor Prediction
- Model: EEGMamba (Mamba-based architecture)
- Training data: 880 recordings (CCD + SyS) from R1-R11 mini releases
- Augmentation: Recommended
- Epochs: 50
- Batch size: 128
- Learning rate: 2e-3
- Best validation NRMSE: [INSERT FROM TRAINING]
- Test NRMSE: [INSERT FROM PREDICTION]

## Key Features
1. Data augmentation (noise, scaling, temporal shifts, channel dropout)
2. Multi-release training (all R1-R11 mini releases)
3. Mamba state-space model architecture
4. Subject-based train/val/test split

## Final Score
- Challenge 1 NRMSE: [INSERT]
- Challenge 2 NRMSE: [INSERT]
- Combined Score: 0.30 × C1 + 0.70 × C2 = [INSERT]

## Code Repository
- GitHub: [If applicable]
- All code included in submission.zip
"""

# Save readme
with open('/content/drive/MyDrive/EEG_Challenge/submission/README.md', 'w') as f:
    f.write(readme)

print("✅ README.md created")
print("\n📝 Edit this file to fill in your actual results before submitting!")
```

### Step 5.2: Calculate Final Score

```python
# Calculate competition score
import pandas as pd

# Load predictions (if they have ground truth)
# If no ground truth, use validation/test metrics from training

c1_nrmse = 0.623  # ← INSERT your actual C1 test NRMSE
c2_nrmse = 0.610  # ← INSERT your actual C2 test NRMSE

final_score = 0.30 * c1_nrmse + 0.70 * c2_nrmse

print("📊 Competition Score Calculation:")
print(f"   Challenge 1 NRMSE: {c1_nrmse:.6f}")
print(f"   Challenge 2 NRMSE: {c2_nrmse:.6f}")
print(f"   Final Score: {final_score:.6f}")
print(f"\n   Formula: 0.30 × {c1_nrmse:.6f} + 0.70 × {c2_nrmse:.6f} = {final_score:.6f}")

# Compare to baseline
baseline_score = 0.735
improvement = baseline_score - final_score
pct_improvement = (improvement / baseline_score) * 100

print(f"\n🎯 Performance vs Baseline:")
print(f"   Baseline: {baseline_score:.6f}")
print(f"   Your score: {final_score:.6f}")
print(f"   Improvement: {improvement:.6f} ({pct_improvement:.1f}% better)")
```

### Step 5.3: Submit to Competition Platform

**Follow competition-specific instructions:**

1. Go to competition website (e.g., Kaggle, CodaLab, etc.)
2. Navigate to "Submit Predictions" or similar
3. Upload `submission.zip` from your Google Drive
4. Fill in submission form:
   - Team name
   - Model description (use README.md content)
   - Code repository (if required)
   - Any additional metadata
5. Click "Submit"
6. ✅ **Submission complete!**

**Wait for results:**
- Competition platform will evaluate your submission
- Check leaderboard for your score
- Compare to baseline and other submissions

---

## Timeline Summary

### Day-by-Day Breakdown

| Day | Phase | Task | Your Time | Auto Time |
|-----|-------|------|-----------|-----------|
| 1 | Setup | Upload & configure | 1h | - |
| 1-2 | Quick Test C1 | Ablation | 5min | 6-12h |
| 2-3 | Quick Test C2 | Ablation | 5min | 6-12h |
| 3 | Review | Analyze results | 30min | - |
| 4-5 | Training C1 | Final model | 15min | 12-18h |
| 6-7 | Training C2 | Final model | 15min | 12-18h |
| 8 | Predictions | Generate & verify | 30min | 1-2h |
| 8 | Submission | Package & submit | 1h | - |

**Total:** 8 days, ~4 hours active time

---

## Troubleshooting

### Problem: Colab Disconnects

**Solution 1:** Use keep-alive script (see Phase 3.2)

**Solution 2:** Check for connectivity
```python
# In a cell, run this periodically
!echo "Still alive at $(date)"
```

**Solution 3:** Use checkpointing
- Training scripts auto-save checkpoints
- Results auto-sync to Drive
- Can resume from checkpoint

### Problem: GPU Not Available

**Solution:**
```python
# Check GPU status
import torch
print(f"CUDA available: {torch.cuda.is_available()}")

# If False:
# 1. Runtime → Change runtime type → GPU
# 2. If still no GPU, wait (free tier) or upgrade to Pro
# 3. Or use CPU (will be 10-50x slower)
```

### Problem: Out of Memory

**Solution:**
```python
# Reduce batch size
BATCH_SIZE = 64  # Instead of 128

# Or clear GPU memory
import torch
torch.cuda.empty_cache()
```

### Problem: Data Not Found

**Solution:**
```python
# Verify data path
!ls -la /content/drive/MyDrive/EEG_Challenge/data/

# If empty, check:
# 1. Drive is mounted
# 2. Path is correct
# 3. Data was uploaded
```

### Problem: Training Fails

**Common causes:**

1. **Missing dependencies:**
```python
!pip install mamba-ssm causal-conv1d
```

2. **Wrong paths:**
```python
# Verify all paths exist
!ls /content/drive/MyDrive/EEG_Challenge/data/
!ls /content/EEGMultiTask/EEGMamba/
```

3. **Code errors:**
```python
# Check error message, scroll up to see full traceback
# Most common: module not found, file not found
```

---

## Tips for Success

### 1. Start Small
- Use mini dataset first
- Quick epochs (10-20) for testing
- Verify pipeline works end-to-end
- Then scale to full

### 2. Monitor Progress
- Check first 30 minutes of any long run
- Look for decreasing loss
- Verify NRMSE is reasonable
- If errors, stop and debug

### 3. Save Everything
- Results auto-save to Drive
- Download important files locally as backup
- Keep multiple checkpoints

### 4. Track Experiments
- Name experiments clearly
- Document what you changed
- Save configs with results
- Easy to compare later

### 5. Use Colab Pro
- $10/month is worth it
- Priority GPU access
- Longer runtimes
- More reliable

---

## Expected Results

### Ablation Study (Phase 2)

**Challenge 1:**
- Baseline: ~0.70 NRMSE
- Best augmentation: ~0.62-0.65 NRMSE
- Improvement: 7-11%

**Challenge 2:**
- Baseline: ~0.75 NRMSE
- Best augmentation: ~0.67-0.70 NRMSE
- Improvement: 7-11%

### Final Training (Phase 3)

**Challenge 1:**
- Expected: 0.58-0.63 NRMSE
- Improvement: 10-17% vs baseline

**Challenge 2:**
- Expected: 0.60-0.65 NRMSE
- Improvement: 13-20% vs baseline

### Competition Score

**Conservative:**
- C1: 0.62, C2: 0.65
- Final: 0.30 × 0.62 + 0.70 × 0.65 = **0.641**
- vs baseline 0.735 = **12.8% better**

**Optimistic:**
- C1: 0.58, C2: 0.60
- Final: 0.30 × 0.58 + 0.70 × 0.60 = **0.594**
- vs baseline 0.735 = **19.2% better**

---

## Summary Checklist

**Phase 1 - Setup:**
- [ ] Colab Pro subscribed
- [ ] Code uploaded to Drive
- [ ] Data uploaded to Drive
- [ ] Notebook configured
- [ ] GPU runtime selected

**Phase 2 - Quick Test:**
- [ ] Challenge 1 ablation complete
- [ ] Challenge 2 ablation complete
- [ ] Best configurations identified
- [ ] Results backed up to Drive

**Phase 3 - Training:**
- [ ] Challenge 1 final model trained
- [ ] Challenge 2 final model trained
- [ ] Models saved to Drive
- [ ] Training metrics look good

**Phase 4 - Submission:**
- [ ] Predictions generated
- [ ] Submission package created
- [ ] submission.zip ready
- [ ] README.md filled out

**Phase 5 - Competition:**
- [ ] Submitted to platform
- [ ] Confirmation received
- [ ] Score calculated
- [ ] Leaderboard checked

**ALL DONE!** 🎉

---

**Created:** October 3, 2025
**Status:** Complete walkthrough for Colab-based competition workflow
**Difficulty:** Beginner-friendly, step-by-step
