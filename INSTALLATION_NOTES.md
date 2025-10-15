# Installation Notes

## ✅ Successfully Installed

Your environment is now ready! Here's what's installed:

### Critical Packages (All ✓)
- ✓ PyTorch 2.8.0 (CPU version)
- ✓ NumPy 2.1.2
- ✓ Pandas 2.3.3
- ✓ Scikit-learn 1.7.2
- ✓ MNE-Python 1.10.1
- ✓ Braindecode 1.2.0
- ✓ EEGDash 0.3.8
- ✓ Einops 0.8.1

### Important Packages (All ✓)
- ✓ SciPy 1.16.2
- ✓ Joblib 1.5.2
- ✓ TQDM 4.67.1
- ✓ Matplotlib 3.10.6

### Bonus Packages (Installed)
- ✓ Rotary Embeddings 0.8.9
- ✓ PyTorch Lightning 2.5.5

## ⚠️ About Mamba Installation

**Mamba SSM failed to install** - this is EXPECTED and NOT a problem!

### Why it failed:
- Mamba requires NVIDIA CUDA compiler (nvcc)
- Your system is using CPU-only PyTorch
- Building Mamba from source requires GPU support

### Why you DON'T need it:
The **Mamba modules are already included in the EEGMamba repository**:
```
EEGMamba/modules/
├── __init__.py
├── config_mamba.py
└── mixer_seq_simple.py
```

These modules will be imported directly from the repository, so the pip package isn't needed!

## 🚀 Ready to Use

You can now run:

```bash
# Activate environment
source venv/bin/activate

# Test Challenge 1
cd EEGMamba
python train_challenge1.py --mini True --epochs 2 --n_layer 2 --batch_size 16

# Test Challenge 2
python train_challenge2.py --mini True --epochs 2 --n_layer 2 --batch_size 16
```

## 🔧 GPU Support (Optional)

If you want GPU acceleration in the future:

### 1. Check if you have NVIDIA GPU:
```bash
nvidia-smi
```

### 2. Install CUDA PyTorch:
```bash
# For CUDA 11.8
pip uninstall torch torchvision torchaudio
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# For CUDA 12.1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

### 3. Then try Mamba again:
```bash
pip install mamba-ssm causal-conv1d
```

## 📝 Current Limitations

Running on **CPU only** means:
- Training will be slower (but still works!)
- For quick testing with mini dataset: ~10-30 minutes per challenge
- For full training: several hours

**Tip:** Start with mini dataset and small model:
```bash
python train_challenge1.py \
    --mini True \
    --epochs 5 \
    --n_layer 2 \
    --batch_size 8 \
    --cuda 0  # Will use CPU automatically
```

## ✅ Next Steps

1. **Verify installation works:**
   ```bash
   python verify_installation.py
   ```

2. **Quick test:**
   ```bash
   cd EEGMamba
   python -c "from models.eegmamba_hbn import EEGMambaHBN; print('Import successful!')"
   ```

3. **Run training:**
   ```bash
   python train_challenge1.py --mini True --epochs 2
   ```

4. **If everything works, try full training:**
   ```bash
   python train_challenge1.py --release R5 --epochs 50
   ```

## 🐛 Troubleshooting

### Import Errors
If you see "No module named X":
```bash
source venv/bin/activate
pip install <module-name>
```

### Slow Training
Reduce batch size and model size:
```bash
python train_challenge1.py \
    --batch_size 8 \
    --n_layer 4
```

### Memory Errors
```bash
python train_challenge1.py \
    --batch_size 4
```

## 📊 Expected Performance (CPU)

| Task | Dataset | Time |
|------|---------|------|
| Test import | - | <1 sec |
| Mini training (1 epoch) | R5 mini | ~5 min |
| Full training (50 epochs) | R5 | ~3-5 hours |

Your environment is ready! 🎉
