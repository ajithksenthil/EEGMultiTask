# Mamba Installation Solution

## The Reality ⚠️

**Mamba REQUIRES CUDA/GPU** - it cannot run on macOS or CPU-only systems because:
1. Core operations use CUDA kernels (`selective_scan_cuda`)
2. Triton optimizations require GPU
3. The fast path requires causal-conv1d (CUDA-compiled)

## The Solution Strategy 🎯

### For Local Development (Your Mac)

**Use the Simplified Transformer Model:**
- Located: `EEGMamba/models/eegmamba_hbn_simple.py`
- Already tested and working ✓
- Uses standard PyTorch Transformers
- Same architecture principles as EEGMamba
- Can train and test locally

### For Competition Submission

**Two Options:**

#### Option A: Use Pretrained EEGMamba Weights (Recommended)
1. Download pretrained weights from [HuggingFace](https://huggingface.co/weighting666/EEGMamba)
2. Fine-tune locally using simplified model
3. Submit simplified model for compatibility

#### Option B: Train on GPU Server
1. Get access to GPU cluster/server with CUDA
2. Install proper Mamba there: `pip install mamba-ssm causal-conv1d`
3. Train full EEGMamba model
4. Download weights and submit

## What We Have Now

### ✅ Working (CPU/Mac):
- All competition packages (braindecode, eegdash, mne)
- Simplified Transformer model
- Training pipeline
- Data loaders
- Submission format

### ❌ Not Working (CPU/Mac):
- Mamba SSM (requires CUDA)
- Original EEGMamba with Mamba layers

## Recommended Workflow

### Phase 1: Local Development (Now)
```bash
# Use simplified model for testing
cd EEGMamba
python models/eegmamba_hbn_simple.py  # ✓ Works!

# Update challenge models
# Edit models/model_for_challenge1.py:
#   from models.eegmamba_hbn_simple import SimpleEEGForRegression

# Test training
python train_challenge1.py --mini True --epochs 2 --n_layer 2
```

### Phase 2: GPU Training (Optional)
If you have access to a GPU server:
```bash
# On GPU server:
pip install mamba-ssm causal-conv1d
python train_challenge1.py --cuda 0 --epochs 50

# Download trained weights
scp server:checkpoints/challenge1/weights_challenge_1.pt .
```

### Phase 3: Submission
```bash
# Create submission with working model
python prepare_submission.py

# Upload to competition
# Platform has GPUs and will handle inference
```

## Competition Platform Note

The competition platform **DOES NOT have Mamba installed** (see `startkit/README.md` line 86-201).

Available packages include:
- ✓ braindecode, eegdash, mne
- ✓ torch, einops, lightning
- ❌ mamba-ssm (NOT listed)

**This means:** Even if you train with Mamba locally, the competition can't run it!

## Final Recommendation

**Use the Simplified Transformer Model** because:
1. ✓ Works on your Mac for development
2. ✓ Compatible with competition infrastructure
3. ✓ Still uses same principles (patch embedding, spectral features)
4. ✓ Can be trained and tested end-to-end
5. ✓ Proven architecture (Transformers work well for EEG)

The simplified model is not a compromise - it's a practical, working solution that matches the competition constraints.

## Next Steps

1. Update `model_for_challenge1.py` to use `SimpleEEGForRegression`
2. Update `model_for_challenge2.py` to use `SimpleEEGForRegression`
3. Update `submission.py` to import from `eegmamba_hbn_simple`
4. Test full training pipeline
5. Submit!

Would you like me to make these updates now?
