# Cloud GPU Setup for EEGMamba Training

Yes! Using cloud GPUs is an excellent solution. Here's how to set it up.

## 🎯 Recommended Cloud Platforms

### Option 1: Google Cloud Platform (GCP) - Recommended
**Pros:**
- $300 free credits for new users
- Easy GPU setup
- Good documentation
- Jupyter notebook support

**Cost:** ~$0.50-1.50/hour for GPU instances

### Option 2: Google Colab Pro
**Pros:**
- Easiest setup (browser-based)
- $10/month for Pro
- Pre-installed CUDA, PyTorch
- Can run for several hours

**Cons:**
- Session limits (up to 24 hours)
- Shared GPUs

### Option 3: AWS EC2
**Pros:**
- Flexible pricing
- Many GPU options
- Good for long-running jobs

**Cost:** ~$0.50-3.00/hour depending on GPU

### Option 4: Vast.ai / Lambda Labs
**Pros:**
- Cheapest option (~$0.20/hour)
- GPU-focused
- Quick setup

## 🚀 Quick Start: Google Colab (Easiest)

### Step 1: Upload to Google Drive
```bash
# On your Mac, compress the project
cd /Users/ajithsenthil/Desktop
tar -czf EEGMultiTask.tar.gz EEGMultiTask/

# Upload EEGMultiTask.tar.gz to Google Drive
```

### Step 2: Create Colab Notebook
1. Go to https://colab.research.google.com
2. Create new notebook
3. Enable GPU: Runtime → Change runtime type → GPU (T4 or A100)

### Step 3: Setup in Colab
```python
# Mount Google Drive
from google.colab import drive
drive.mount('/content/drive')

# Extract project
!cd /content && tar -xzf /content/drive/MyDrive/EEGMultiTask.tar.gz
%cd /content/EEGMultiTask

# Install dependencies
!pip install mamba-ssm causal-conv1d
!pip install -r requirements.txt

# Verify GPU
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"GPU: {torch.cuda.get_device_name(0)}")
```

### Step 4: Train
```python
# Train Challenge 1
!cd EEGMamba && python train_challenge1.py \
    --data_dir ../data \
    --release R5 \
    --mini True \
    --batch_size 128 \
    --epochs 50 \
    --cuda 0

# Download weights
from google.colab import files
files.download('EEGMamba/checkpoints/challenge1/weights_challenge_1.pt')
```

## 🔧 GCP Compute Engine Setup (More Control)

### Step 1: Create GCP Account
1. Go to https://cloud.google.com
2. Sign up ($300 free credits)
3. Create new project

### Step 2: Create GPU VM Instance
```bash
# Set project
export PROJECT_ID="your-project-id"
gcloud config set project $PROJECT_ID

# Create VM with GPU
gcloud compute instances create eegmamba-gpu \
    --zone=us-central1-a \
    --machine-type=n1-standard-4 \
    --accelerator=type=nvidia-tesla-t4,count=1 \
    --image-family=pytorch-latest-gpu \
    --image-project=deeplearning-platform-release \
    --boot-disk-size=100GB \
    --maintenance-policy=TERMINATE

# SSH into instance
gcloud compute ssh eegmamba-gpu --zone=us-central1-a
```

### Step 3: Setup on VM
```bash
# On the VM:
cd ~
git clone <your-repo-url> EEGMultiTask  # Or upload files

cd EEGMultiTask

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install CUDA-enabled PyTorch
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Install Mamba (will work with GPU!)
pip install mamba-ssm causal-conv1d

# Install other requirements
pip install -r requirements.txt

# Verify GPU
python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}')"
```

### Step 4: Upload Data
```bash
# From your Mac:
gcloud compute scp --recurse \
    /Users/ajithsenthil/Desktop/EEGMultiTask/data \
    eegmamba-gpu:~/EEGMultiTask/ \
    --zone=us-central1-a
```

### Step 5: Train
```bash
# On the VM:
cd EEGMamba

# Train Challenge 1
python train_challenge1.py \
    --data_dir ../data \
    --release R5 \
    --batch_size 128 \
    --epochs 100 \
    --cuda 0 \
    --use_pretrained True

# Train Challenge 2
python train_challenge2.py \
    --data_dir ../data \
    --releases R5 \
    --batch_size 128 \
    --epochs 50 \
    --cuda 0
```

### Step 6: Download Results
```bash
# From your Mac:
gcloud compute scp --recurse \
    eegmamba-gpu:~/EEGMultiTask/EEGMamba/checkpoints \
    /Users/ajithsenthil/Desktop/EEGMultiTask/EEGMamba/ \
    --zone=us-central1-a
```

### Step 7: Cleanup
```bash
# Stop instance (to save money)
gcloud compute instances stop eegmamba-gpu --zone=us-central1-a

# Or delete when done
gcloud compute instances delete eegmamba-gpu --zone=us-central1-a
```

## 💰 Cost Comparison

| Platform | GPU Type | Cost/Hour | Free Credits |
|----------|----------|-----------|--------------|
| Colab Pro | T4/V100 | $10/month | - |
| GCP T4 | Tesla T4 | ~$0.35 | $300 |
| GCP V100 | Tesla V100 | ~$2.50 | $300 |
| AWS p3.2xlarge | V100 | ~$3.00 | Varies |
| Vast.ai | RTX 3090 | ~$0.20 | - |

### Estimated Costs:
- **Mini dataset testing:** ~1-2 hours = $0.35-0.70 (GCP T4)
- **Full training (both challenges):** ~6-10 hours = $2-3.50 (GCP T4)

## 📋 Recommended Workflow

### 1. Local Development (Mac)
```bash
# Test code, verify data loading
cd EEGMamba
python models/eegmamba_hbn_simple.py  # Test with simplified model
```

### 2. Cloud Training (GCP/Colab)
```bash
# Upload to cloud
# Train with full EEGMamba + Mamba
# Download weights
```

### 3. Local Submission Prep
```bash
# Use trained weights
# Create submission
python prepare_submission.py
```

## 🔥 Quick Start Script for GCP

Save this as `setup_gcp.sh`:

```bash
#!/bin/bash
# Quick setup script for GCP

# Create instance
gcloud compute instances create eegmamba-gpu \
    --zone=us-central1-a \
    --machine-type=n1-standard-4 \
    --accelerator=type=nvidia-tesla-t4,count=1 \
    --image-family=pytorch-latest-gpu \
    --image-project=deeplearning-platform-release \
    --boot-disk-size=100GB \
    --maintenance-policy=TERMINATE

# Wait for instance to start
sleep 30

# Upload code
gcloud compute scp --recurse \
    ../EEGMultiTask \
    eegmamba-gpu:~/ \
    --zone=us-central1-a

# SSH and setup
gcloud compute ssh eegmamba-gpu --zone=us-central1-a --command="
cd EEGMultiTask
python3 -m venv venv
source venv/bin/activate
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install mamba-ssm causal-conv1d
pip install -r requirements.txt
python -c 'import torch; print(f\"CUDA: {torch.cuda.is_available()}\")'
"

echo "Setup complete! SSH into instance:"
echo "gcloud compute ssh eegmamba-gpu --zone=us-central1-a"
```

## 🎓 Step-by-Step First Time Setup

### For Google Colab (Simplest):

1. **Open Colab:** https://colab.research.google.com
2. **New Notebook** → Enable GPU
3. **Upload your data** to Google Drive
4. **Run this:**
   ```python
   !git clone https://github.com/wjq-learning/EEGMamba.git
   %cd EEGMamba
   !pip install mamba-ssm causal-conv1d einops

   # Test
   !python -c "import torch; print(torch.cuda.is_available())"
   !python models/eegmamba.py
   ```

### For GCP (More Control):

1. **Sign up:** https://cloud.google.com ($300 credits)
2. **Enable APIs:** Compute Engine API
3. **Create VM:** Use web UI or command above
4. **Upload code:** Via gcloud scp or git
5. **Train:** SSH in and run training scripts
6. **Download:** Get weights back to your Mac

## ⚠️ Important Notes

1. **Remember to stop/delete instances** when not using them!
2. **Monitor costs** in GCP console
3. **Use tmux/screen** for long-running jobs:
   ```bash
   tmux new -s training
   python train_challenge1.py ...
   # Ctrl+B then D to detach
   # tmux attach -t training to reattach
   ```

4. **Save checkpoints frequently** in training script

## 🚀 Ready to Start?

**Easiest Path:**
1. Try Colab first (free/cheap)
2. If you like it, upgrade to Colab Pro for longer sessions
3. Or switch to GCP for full control

**What to do now:**
1. Choose platform (I recommend starting with Colab)
2. Follow the Quick Start for that platform
3. Train models with full Mamba
4. Download weights
5. Create submission on your Mac

Would you like me to create a detailed Colab notebook for you?
