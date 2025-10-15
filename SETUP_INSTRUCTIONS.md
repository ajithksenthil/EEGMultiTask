# Environment Setup Instructions

## Quick Setup (Automated)

### macOS/Linux:
```bash
cd /Users/ajithsenthil/Desktop/EEGMultiTask
chmod +x setup_environment.sh
./setup_environment.sh
```

### Windows:
```cmd
cd C:\path\to\EEGMultiTask
setup_environment.bat
```

---

## Manual Setup (Step by Step)

If the automated script doesn't work, follow these steps:

### Step 1: Create Virtual Environment

```bash
# Navigate to project directory
cd /Users/ajithsenthil/Desktop/EEGMultiTask

# Create virtual environment
python3 -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt.

### Step 2: Upgrade pip

```bash
pip install --upgrade pip setuptools wheel
```

### Step 3: Install PyTorch

**For CPU only:**
```bash
pip install torch torchvision torchaudio
```

**For CUDA 11.8 (NVIDIA GPU):**
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

**For CUDA 12.1 (NVIDIA GPU):**
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

**For macOS with Apple Silicon (M1/M2):**
```bash
pip install torch torchvision torchaudio
```

### Step 4: Install Mamba (May require C++ compiler)

```bash
pip install mamba-ssm causal-conv1d
```

**If this fails:**

- **macOS:** Install Xcode Command Line Tools
  ```bash
  xcode-select --install
  ```

- **Linux (Ubuntu/Debian):**
  ```bash
  sudo apt-get update
  sudo apt-get install build-essential python3-dev
  ```

- **Windows:** Install Visual Studio Build Tools
  - Download from: https://visualstudio.microsoft.com/downloads/
  - Select "Desktop development with C++" workload

### Step 5: Install Core Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Install EEGMamba Requirements

```bash
pip install -r EEGMamba/requirements.txt
```

### Step 7: Verify Installation

```bash
python -c "import torch; print(f'PyTorch: {torch.__version__}')"
python -c "import mne; print(f'MNE: {mne.__version__}')"
python -c "import braindecode; print('Braindecode: OK')"
python -c "import eegdash; print('EEGDash: OK')"
python -c "import mamba_ssm; print('Mamba: OK')"
```

If all commands succeed, you're ready!

---

## Common Installation Issues

### Issue 1: "No module named 'mamba_ssm'"

**Solution:** Mamba requires compilation. Install build tools:

```bash
# macOS
xcode-select --install

# Linux
sudo apt-get install build-essential python3-dev

# Windows
# Install Visual Studio Build Tools with C++ support
```

Then retry:
```bash
pip install mamba-ssm causal-conv1d
```

### Issue 2: "No module named 'eegdash'"

**Solution:**
```bash
pip install eegdash
```

If still failing:
```bash
pip install git+https://github.com/sccn/eegdash.git
```

### Issue 3: "No module named 'braindecode'"

**Solution:**
```bash
pip install braindecode
```

### Issue 4: "No module named 'einops'"

**Solution:**
```bash
pip install einops
```

### Issue 5: "No module named 'rotary_embedding_torch'"

**Solution:**
```bash
pip install rotary-embedding-torch
```

### Issue 6: CUDA/GPU Issues

**Check CUDA availability:**
```python
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
```

If False but you have an NVIDIA GPU:
1. Check NVIDIA driver is installed
2. Reinstall PyTorch with correct CUDA version
3. See: https://pytorch.org/get-started/locally/

### Issue 7: Memory Issues During Installation

**Solution:** Install packages one at a time:
```bash
pip install torch
pip install numpy
pip install pandas
pip install mne
pip install braindecode
pip install eegdash
# ... etc
```

---

## Minimal Installation (For Testing)

If you want to just test the code without full functionality:

```bash
python3 -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

pip install torch numpy pandas scikit-learn tqdm
pip install einops

# Try running a simple test
python -c "import torch; import numpy; import pandas; print('Basic packages OK')"
```

---

## Package Versions (Tested)

For reference, these versions are known to work:

```
torch==2.2.0
numpy==1.26.3
pandas==2.2.0
mne==1.6.1
braindecode==0.8.1
eegdash==0.3.8
einops==0.7.0
mamba-ssm==1.2.0
scikit-learn==1.4.0
```

To install exact versions:
```bash
pip install torch==2.2.0 numpy==1.26.3 pandas==2.2.0
```

---

## After Installation

### Activate Environment (Each Time)

```bash
# macOS/Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### Deactivate Environment

```bash
deactivate
```

### Test Installation

```bash
cd EEGMamba
python -c "from models.eegmamba_hbn import EEGMambaHBN; print('Import successful!')"
```

### Quick Test Run

```bash
# Make sure you're in the activated environment
python train_challenge1.py --mini True --epochs 1 --n_layer 2 --batch_size 4
```

If this runs without errors, your environment is set up correctly!

---

## Need Help?

1. Check the error message carefully
2. Try installing the missing package directly: `pip install <package-name>`
3. Check Python version: `python --version` (should be 3.8+)
4. Check pip version: `pip --version`
5. Try creating a fresh virtual environment

For competition-specific issues, see:
- Competition: https://github.com/eeg2025/startkit/issues
- EEGMamba: https://github.com/wjq-learning/EEGMamba/issues
