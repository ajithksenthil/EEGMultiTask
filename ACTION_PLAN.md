# EEG Foundation Challenge - Action Plan

## 🎯 Competition Summary

**Goal:** Complete both Challenge 1 (Response Time) and Challenge 2 (P-factor) predictions

**Current Status:**
- ✅ Successfully trained Challenge 1 on R1_mini (20 subjects)
- ✅ Achieved Val RMSE: 0.335, Test RMSE: 0.468
- ✅ Confirmed model architecture works on Google Colab
- ⚠️ Only have mini dataset (R1_mini_L100_bdf) locally

## 📊 Data Requirements

Based on starter kit analysis:
- **Primary Dataset:** R5 release (this is the main release referenced in examples)
- **Format:** BDF (100Hz, 0.5-50Hz filtered, 129 channels)
- **Two versions needed:**
  - R5_mini_L100_bdf (~20 subjects) - for quick testing
  - R5_L100_bdf (full) - for final training

**Tasks in R5:**
- Passive: Resting State, Surround Suppression, Movie Watching
- Active: Contrast Change Detection (CCD), Sequence Learning, Symbol Search

## 🗺️ Step-by-Step Action Plan

### Phase 1: Data Acquisition ⬇️
**Estimated Time: 2-4 hours (depending on internet speed)**

1. **Download R5 Dataset**
   - Options:
     - AWS S3: `s3://nmdatasets/NeurIPS2025/R5_L100_bdf/`
     - Google Drive (backup)
     - SCCN Download Server

2. **Storage Planning**
   - Mini releases: ~5-10 GB each
   - Full releases: ~50-150 GB (estimate)
   - Recommended: Use external drive or cloud storage

3. **Download Command** (AWS CLI):
   ```bash
   # Install AWS CLI if needed
   pip install awscli

   # Download R5 full dataset
   aws s3 sync s3://nmdatasets/NeurIPS2025/R5_L100_bdf/ \
       /path/to/EEGMultiTask/data/R5_L100_bdf/ \
       --no-sign-request
   ```

### Phase 2: Challenge 1 - Full Training 🧠
**Estimated Time: 4-8 hours training**

1. **Strategy:**
   - Use passive tasks (RS, SuS, MW) for pretraining (optional but recommended)
   - Fine-tune on CCD task for response time prediction

2. **Training on Google Colab:**
   ```bash
   # Upload to Google Drive
   cd /Users/ajithsenthil/Desktop
   tar -czf R5_data.tar.gz EEGMultiTask/data/R5_L100_bdf/
   # Upload to Google Drive

   # In Colab:
   python train_challenge1.py \
       --data_dir ../data \
       --release R5 \
       --mini False \
       --batch_size 128 \
       --epochs 100 \
       --lr 1e-3 \
       --use_pretrained True \
       --cuda 0
   ```

3. **Expected Improvements:**
   - More data should improve generalization
   - Full dataset RMSE target: < 0.40

### Phase 3: Challenge 2 - P-Factor Training 🧬
**Estimated Time: 3-6 hours training**

1. **Strategy:**
   - Train on all tasks from R5
   - Predict psychopathology factor
   - Use L1 loss (MAE metric)

2. **Training Command:**
   ```bash
   python train_challenge2.py \
       --data_dir ../data \
       --releases R5 \
       --mini False \
       --batch_size 128 \
       --epochs 50 \
       --lr 2e-3 \
       --use_pretrained True \
       --cuda 0
   ```

3. **Expected Performance:**
   - Target MAE: TBD (no baseline yet)

### Phase 4: Submission Preparation 📦
**Estimated Time: 1-2 hours**

1. **Download Trained Weights from Colab:**
   ```python
   # In Colab
   from google.colab import files
   files.download('EEGMamba/checkpoints/challenge1/weights_challenge_1.pt')
   files.download('EEGMamba/checkpoints/challenge2/weights_challenge_2.pt')
   ```

2. **Test Locally:**
   ```bash
   python submission.py
   ```

3. **Create Submission Package:**
   ```bash
   python prepare_submission.py
   ```

4. **Verify Package Contains:**
   - ✅ submission.py
   - ✅ weights_challenge_1.pt
   - ✅ weights_challenge_2.pt
   - ✅ models/ directory
   - ✅ requirements.txt

### Phase 5: Optimization (Optional) 🚀
**Estimated Time: Variable**

Potential improvements:
1. **Hyperparameter tuning:**
   - Learning rate: try 5e-4, 1e-3, 2e-3
   - Batch size: try 64, 128, 256
   - Number of layers: try 8, 12, 16

2. **Architecture modifications:**
   - Add dropout for regularization
   - Try different pooling strategies
   - Experiment with multi-task learning

3. **Data augmentation:**
   - Time shifting
   - Channel dropout
   - Gaussian noise

4. **Ensemble methods:**
   - Train multiple models with different seeds
   - Average predictions

## 📋 Immediate Next Steps

### Option A: Use Colab (Recommended - Free/Cheap)
1. ✅ You already have R1_mini working
2. **Next:** Download R5 full dataset
3. Upload to Google Drive
4. Train both challenges on Colab
5. Download weights

**Pros:**
- $10/month for Colab Pro
- Easy setup
- Already working

**Cons:**
- Session limits
- Data upload time

### Option B: Use GCP (More Control)
1. Set up GCP instance with GPU
2. Upload data via gsutil
3. Train both challenges
4. Download weights

**Pros:**
- Full control
- No session limits
- $300 free credits

**Cons:**
- More setup complexity
- Need to monitor costs

## 💰 Cost Estimates

### Colab Pro ($10/month):
- Unlimited runs
- T4 GPU access
- 24-hour session limits
- **Total: $10**

### GCP with T4 GPU (~$0.35/hour):
- Data upload: 1 hour = $0.35
- Challenge 1 training: 8 hours = $2.80
- Challenge 2 training: 6 hours = $2.10
- Testing/debugging: 2 hours = $0.70
- **Total: ~$6.00** (well within $300 credits)

## 🎓 Learning from Your Mini Training

Your R1_mini results were excellent:
- Model converged well ✅
- No overfitting ✅
- Good validation/test split ✅

For full training:
1. Monitor for overfitting with more data
2. May need more epochs (100+ for Challenge 1)
3. Early stopping will help prevent overtraining
4. Save best model by validation metric

## 🔧 Technical Fixes Needed

1. **Shape mismatch warning:**
   ```python
   # Fix in loss calculation
   # Current: y shape [batch, 1, 1] vs pred [batch, 1]
   # Change: y = y.squeeze(-1) before loss
   ```

2. **DataLoader workers:** Already warned but working fine

## 🚦 Decision Point: Which Path?

**My Recommendation: Colab Pro**
- Easiest continuation from your success
- Cheapest option
- You're already set up
- Just need to:
  1. Download R5 full
  2. Upload to Drive
  3. Run your working notebook with `mini=False`

## 📞 Questions to Answer

1. **How much time until submission deadline?**
   - This determines if you can experiment or need to train ASAP

2. **Do you want to optimize further or just complete both challenges?**
   - Complete first → Use working setup, train on full data
   - Optimize → Try different architectures/hyperparameters

3. **Data download preference?**
   - AWS S3 (fastest with good connection)
   - Google Drive (easier, might be slower)

## 🎯 Recommended Immediate Action

**Right now, do this:**

1. **Start R5 data download** (can take hours, so start ASAP):
   ```bash
   # Install AWS CLI
   pip install awscli

   # Check available releases
   aws s3 ls s3://nmdatasets/NeurIPS2025/ --no-sign-request

   # Download R5 (full)
   mkdir -p ~/Desktop/EEGMultiTask/data
   aws s3 sync s3://nmdatasets/NeurIPS2025/R5_L100_bdf/ \
       ~/Desktop/EEGMultiTask/data/R5_L100_bdf/ \
       --no-sign-request
   ```

2. **While downloading, prepare Colab:**
   - Organize Google Drive folder
   - Clear space if needed
   - Test that your existing notebook still works

3. **Once downloaded:**
   - Compress and upload to Drive
   - Update Colab notebook to use R5
   - Train Challenge 1
   - Train Challenge 2
   - Create submission

**Total estimated time: 1-2 days (mostly training time)**

---

## ✅ Success Criteria

- [ ] Challenge 1: RMSE < 0.45 on test set
- [ ] Challenge 2: Model trains and produces predictions
- [ ] Submission package created successfully
- [ ] Both models run in submission.py without errors
- [ ] Ready to submit to competition!
