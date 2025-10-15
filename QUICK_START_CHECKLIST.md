# ⚡ Quick Start Checklist - Win the EEG Challenge

**Ultra-fast reference for getting started NOW**

---

## 🎯 Choose Your Path

### Path A: Quick Win (3 days, $10, Medium Performance)
```
Day 1: Upload to Drive (1h) → Run Colab (12h automatic)
Day 2: Run Colab C2 (12h automatic)
Day 3: Submit (2h)
Expected score: ~0.66 (vs 0.74 baseline) = 11% better
```

### Path B: Optimal Win (8 days, $150, High Performance) ⭐ RECOMMENDED
```
Day 1: Quick ablation (12h automatic)
Days 2-5: Comprehensive ablation GCP (automatic)
Days 6-7: Final training GCP (automatic)
Day 8: Submit
Expected score: ~0.59 (vs 0.74 baseline) = 20% better
```

---

## ✅ Step-by-Step (Path B - Recommended)

### Step 1: Local Prep (15 min)

```bash
cd ~/Desktop/EEGMultiTask

# Make scripts executable
chmod +x gcp_setup_and_run.sh
chmod +x gcp_cleanup.sh

# Verify files
ls -1
# Should see:
# - EEG_Ablation_Colab.ipynb ✓
# - colab_ablation_runner.py ✓
# - gcp_setup_and_run.sh ✓
# - AUTOMATED_WINNING_STRATEGY.md ✓
```

### Step 2: Upload to Google Drive (30-60 min)

**In Google Drive:**
1. Create folder: `EEG_Challenge`
2. Inside, create: `data` and `code`
3. Upload entire `EEGMultiTask` folder → `code/`
4. Upload your data releases → `data/`

**Verify structure:**
```
Google Drive/
└── EEG_Challenge/
    ├── code/
    │   └── EEGMultiTask/  (this whole repo)
    └── data/
        ├── R1_mini/
        ├── R2_mini/
        └── ... (all releases)
```

### Step 3: Open Colab Notebook (5 min)

1. In Google Drive, find `EEG_Challenge/code/EEGMultiTask/EEG_Ablation_Colab.ipynb`
2. Right-click → Open with → Google Colaboratory
3. Runtime → Change runtime type → GPU (T4)
4. (Optional) Subscribe to Colab Pro ($10/month) for priority GPU

### Step 4: Configure Notebook (2 min)

**Edit Cell 2:**
```python
ABLATION_MODE = 'quick'  # Start with quick
CHALLENGE = '1'  # Start with Challenge 1
DRIVE_ROOT = '/content/drive/MyDrive/EEG_Challenge'
USE_MINI = True  # Use mini for quick testing
```

### Step 5: Run Everything (Automatic!)

Click: `Runtime → Run all`

**What happens:**
- ✅ Mounts Google Drive
- ✅ Copies code to Colab
- ✅ Installs dependencies
- ✅ Runs ablation study (5 experiments)
- ✅ Auto-saves results to Drive
- ✅ Generates recommendation

**Time:** 6-12 hours (automatic, can close laptop)

### Step 6: Check Results (5 min)

**In Colab, scroll to bottom:**
- See top 5 configurations
- See best configuration
- Note the recommendation

**Or in Google Drive:**
```
EEG_Challenge/ablation_results/
└── ablation_results_c1_quick/
    ├── summary_report.txt  ← Read this!
    └── summary.csv
```

### Step 7: Run Challenge 2 (Automatic)

**Edit Cell 2 again:**
```python
CHALLENGE = '2'  # Change to Challenge 2
```

**Run all cells again**

**Time:** Another 6-12 hours

### Step 8: Move to GCP (If needed) (10 min setup)

**If Colab is working fine, skip this. Use only if:**
- Colab sessions timeout
- Want comprehensive ablation
- Need faster GPUs

**Setup GCP:**
```bash
# Install gcloud CLI
# https://cloud.google.com/sdk/docs/install

# Login
gcloud auth login

# Create project (or use existing)
gcloud projects create eeg-challenge-project

# Set project
gcloud config set project eeg-challenge-project

# Enable Compute Engine API
gcloud services enable compute.googleapis.com
```

**Edit gcp_setup_and_run.sh:**
```bash
# Line 11: Change PROJECT_ID
PROJECT_ID="eeg-challenge-project"  # Your project ID
```

**Run comprehensive ablation:**
```bash
bash gcp_setup_and_run.sh comprehensive 1
```

**What happens:**
- ✅ Creates VM with GPU
- ✅ Installs everything
- ✅ Downloads data from Drive
- ✅ Runs 20+ experiments
- ✅ Uploads results to Drive
- ✅ ~2-3 days automatic

### Step 9: Train Final Models (Automatic)

**After ablation completes, check best configuration:**
```python
# In summary_report.txt
# Example output:
# Best configuration: aug_recommended
# Test NRMSE: 0.623
```

**Train Challenge 1 final:**
```bash
# On GCP VM or Colab
python EEGMamba/train_challenge1_multi_release.py \
  --data_dir ~/data \
  --mini False \
  --epochs 100 \
  --augmentation recommended \
  --save_dir final_models/c1
```

**Train Challenge 2 final:**
```bash
python EEGMamba/train_challenge2_multi_release.py \
  --data_dir ~/data \
  --mini False \
  --epochs 50 \
  --augmentation recommended \
  --save_dir final_models/c2
```

**Time:** 12-18 hours each (automatic)

### Step 10: Generate Predictions (10 min)

```bash
# Challenge 1
python EEGMamba/predict_challenge1.py \
  --model_path final_models/c1/weights_challenge_1.pt \
  --data_dir ~/data \
  --output_file c1_predictions.csv

# Challenge 2
python EEGMamba/predict_challenge2.py \
  --model_path final_models/c2/weights_challenge_2.pt \
  --data_dir ~/data \
  --output_file c2_predictions.csv
```

### Step 11: Create Submission (10 min)

```bash
mkdir submission
cp final_models/c1/weights_challenge_1.pt submission/
cp final_models/c2/weights_challenge_2.pt submission/
cp c1_predictions.csv submission/
cp c2_predictions.csv submission/
cp EEGMamba/predict_*.py submission/

zip -r submission.zip submission/
```

### Step 12: Submit to Competition (10 min)

1. Go to competition website
2. Upload `submission.zip`
3. Fill in metadata form
4. Click Submit
5. **DONE!** 🎉

---

## 🚨 Common Issues & Fixes

### Issue: "No module named 'mamba_ssm'"

**Fix:**
```bash
pip install causal-conv1d mamba-ssm
```

### Issue: Colab disconnects after 12 hours

**Fix:**
- Results are auto-saved to Drive
- Checkpoint allows resuming
- Or use GCP for longer runs

### Issue: Out of GPU memory

**Fix:**
```python
# In notebook, cell 2:
BATCH_SIZE = 64  # Reduce from 128
```

### Issue: GCP quota exceeded

**Fix:**
- Use different region
- Request quota increase
- Or use Colab

### Issue: Slow data upload to Drive

**Fix:**
- Upload during off-peak hours
- Use Drive desktop app for large files
- Or upload directly to GCS

---

## 📊 Expected Results

### After Quick Ablation (Day 1-2)

```
Baseline:        NRMSE = 0.70
Best from quick: NRMSE = 0.63-0.66
Improvement:     -0.04 to -0.07 (6-10%)
```

### After Comprehensive Ablation (Day 5)

```
Baseline:        NRMSE = 0.70
Best from comprehensive: NRMSE = 0.58-0.63
Improvement:     -0.07 to -0.12 (10-17%)
```

### After Final Training (Day 7)

```
Challenge 1: 0.55-0.60
Challenge 2: 0.58-0.63
Final Score: 0.30 × C1 + 0.70 × C2 = 0.57-0.61
Baseline:    0.74
Improvement: -0.13 to -0.17 (18-23% better!)
```

---

## 💰 Cost Breakdown

### Minimal (Colab only)
- Colab Pro: $10/month
- **Total: $10**

### Recommended (Colab + GCP)
- Colab Pro: $10
- GCP ablation (T4, 4 days): ~$62
- GCP training (V100, 1.5 days): ~$108
- **Total: ~$180**

### Premium (GCP with A100)
- GCP ablation (A100, 2 days): ~$240
- GCP training (A100, 1 day): ~$120
- **Total: ~$360**

---

## ⏰ Time Breakdown

### Your Active Time
- Setup: 1 hour
- Configuration: 30 min
- Result analysis: 1 hour
- Submission: 30 min
- **Total: 3 hours hands-on**

### Automatic Time
- Quick ablation: 12 hours
- Comprehensive ablation: 2-4 days
- Final training: 1-2 days
- **Total: 4-7 days automatic**

---

## 🎯 Success Checklist

Before submitting, verify:

- [ ] Ran ablation study (quick or comprehensive)
- [ ] Found best configuration (NRMSE < 0.70)
- [ ] Trained final models with best config
- [ ] Generated predictions for both challenges
- [ ] Predictions look reasonable (no NaN, proper range)
- [ ] Calculated expected competition score
- [ ] Created submission.zip
- [ ] Tested inference scripts
- [ ] Backed up everything to Drive
- [ ] Ready to submit!

---

## 🏆 Final Tips

**To maximize score:**
1. ✅ Use comprehensive ablation (worth the time)
2. ✅ Train on full dataset (mini=False)
3. ✅ Use best augmentation from ablation
4. ✅ Ensemble top 3 models if time permits
5. ✅ Check for data leakage (train/val/test split)

**To minimize cost:**
1. ✅ Use Colab for quick testing
2. ✅ Use GCP T4 for ablation (not V100)
3. ✅ Delete VM immediately after use
4. ✅ Use preemptible instances (70% cheaper)
5. ✅ Set budget alerts

**To save time:**
1. ✅ Start data upload ASAP (takes longest)
2. ✅ Run quick ablation while sleeping
3. ✅ Use automated scripts (don't babysit)
4. ✅ Monitor via email alerts, not constant checking
5. ✅ Have backup plan (Colab if GCP fails)

---

## 📞 Quick Commands Reference

```bash
# Colab: Just run notebook cells!

# GCP: Setup and run
bash gcp_setup_and_run.sh comprehensive 1

# GCP: Monitor
gcloud compute ssh eeg-ablation-vm --zone=us-central1-a
tail -f ablation.log

# GCP: Cleanup
bash gcp_cleanup.sh

# Local: Create submission
zip -r submission.zip submission/
```

---

**You're ready! Start with Step 1 and let the automation do the work.** 🚀

**Good luck winning the competition!** 🏆
