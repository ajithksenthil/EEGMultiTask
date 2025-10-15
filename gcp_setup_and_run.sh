#!/bin/bash

################################################################################
# GCP Setup and Ablation Runner
#
# Automates the entire process of:
# 1. Creating GCP VM with GPU
# 2. Installing dependencies
# 3. Downloading data from Google Drive
# 4. Running ablation studies
# 5. Uploading results back to Drive
#
# Usage:
#   bash gcp_setup_and_run.sh [quick|comprehensive] [1|2]
#
# Example:
#   bash gcp_setup_and_run.sh comprehensive 1
#
################################################################################

set -e  # Exit on error

# ========================================
# Configuration
# ========================================

# GCP settings
PROJECT_ID="eeg-challenge-project"  # Change to your project ID
ZONE="us-central1-a"  # Zone with GPU availability
INSTANCE_NAME="eeg-ablation-vm"

# VM configuration
MACHINE_TYPE="n1-highmem-8"  # 8 vCPUs, 52 GB RAM
GPU_TYPE="nvidia-tesla-t4"  # T4 GPU (cheaper, good performance)
GPU_COUNT=1
BOOT_DISK_SIZE="200GB"
IMAGE_FAMILY="pytorch-latest-gpu"
IMAGE_PROJECT="deeplearning-platform-release"

# Ablation settings
MODE=${1:-"quick"}  # quick or comprehensive
CHALLENGE=${2:-"1"}  # 1 or 2

# Google Drive settings
# Note: Drive sync is handled via rclone (configured during VM setup)
# No folder ID needed - rclone will sync entire gdrive:EEG_Challenge/

echo "========================================="
echo "GCP EEG Ablation Study Setup"
echo "========================================="
echo "Mode: $MODE"
echo "Challenge: $CHALLENGE"
echo "Instance: $INSTANCE_NAME"
echo "========================================="

# ========================================
# Step 1: Create GCP VM Instance
# ========================================

echo -e "\n📦 Creating GCP VM instance..."

gcloud compute instances create $INSTANCE_NAME \
    --project=$PROJECT_ID \
    --zone=$ZONE \
    --machine-type=$MACHINE_TYPE \
    --accelerator="type=$GPU_TYPE,count=$GPU_COUNT" \
    --maintenance-policy=TERMINATE \
    --boot-disk-size=$BOOT_DISK_SIZE \
    --image-family=$IMAGE_FAMILY \
    --image-project=$IMAGE_PROJECT \
    --scopes=https://www.googleapis.com/auth/cloud-platform \
    --metadata="install-nvidia-driver=True"

echo "✅ VM instance created: $INSTANCE_NAME"

# Wait for instance to be ready
echo "⏳ Waiting for instance to be ready..."
sleep 30

# ========================================
# Step 2: Setup Script (runs on VM)
# ========================================

echo -e "\n📝 Creating setup script..."

cat > /tmp/vm_setup.sh << 'SETUP_SCRIPT'
#!/bin/bash
set -e

echo "========================================="
echo "VM Setup Starting"
echo "========================================="

# Install system dependencies
sudo apt-get update
sudo apt-get install -y git wget unzip

# Install Python dependencies
pip install --upgrade pip
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install numpy pandas scikit-learn tqdm
pip install mne braindecode
pip install causal-conv1d mamba-ssm

# Install Google Drive CLI (rclone)
curl https://rclone.org/install.sh | sudo bash

echo "✅ Dependencies installed"

# Verify GPU
python << 'PYEOF'
import torch
print(f"\n🎮 GPU Check:")
print(f"   Available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"   Device: {torch.cuda.get_device_name(0)}")
    print(f"   Count: {torch.cuda.device_count()}")
PYEOF

echo "========================================="
echo "VM Setup Complete"
echo "========================================="
SETUP_SCRIPT

chmod +x /tmp/vm_setup.sh

# ========================================
# Step 3: Copy and Run Setup Script
# ========================================

echo -e "\n🚀 Running setup on VM..."

gcloud compute scp /tmp/vm_setup.sh $INSTANCE_NAME:/tmp/vm_setup.sh \
    --zone=$ZONE \
    --project=$PROJECT_ID

gcloud compute ssh $INSTANCE_NAME \
    --zone=$ZONE \
    --project=$PROJECT_ID \
    --command="bash /tmp/vm_setup.sh"

echo "✅ VM setup complete"

# ========================================
# Step 4: Transfer Code and Data
# ========================================

echo -e "\n📤 Transferring code to VM..."

# Copy entire EEGMultiTask directory
gcloud compute scp --recurse ./EEGMultiTask $INSTANCE_NAME:/home/$USER/ \
    --zone=$ZONE \
    --project=$PROJECT_ID

echo "✅ Code transferred"

# ========================================
# Step 5: Download Data from Google Drive
# ========================================

echo -e "\n📥 Setting up Google Drive access on VM..."

cat > /tmp/download_data.sh << 'DOWNLOAD_SCRIPT'
#!/bin/bash
set -e

echo "Configuring rclone for Google Drive..."

# Configure rclone (you'll need to authenticate)
rclone config create gdrive drive scope drive

# Download data
mkdir -p ~/data
echo "Downloading data from Google Drive..."
rclone copy gdrive:EEG_Challenge/data ~/data -P --transfers 8

echo "✅ Data downloaded to ~/data"
ls -lh ~/data
DOWNLOAD_SCRIPT

chmod +x /tmp/download_data.sh

gcloud compute scp /tmp/download_data.sh $INSTANCE_NAME:/tmp/download_data.sh \
    --zone=$ZONE \
    --project=$PROJECT_ID

echo "⚠️  You need to authenticate with Google Drive on the VM"
echo "   Run this command to connect and authenticate:"
echo ""
echo "   gcloud compute ssh $INSTANCE_NAME --zone=$ZONE --project=$PROJECT_ID"
echo "   Then run: bash /tmp/download_data.sh"
echo ""
read -p "Press Enter when data download is complete..."

# ========================================
# Step 6: Run Ablation Study
# ========================================

echo -e "\n🎯 Starting ablation study..."

cat > /tmp/run_ablation.sh << ABLATION_SCRIPT
#!/bin/bash
set -e

cd ~/EEGMultiTask

echo "========================================="
echo "Starting Ablation Study"
echo "========================================="
echo "Mode: $MODE"
echo "Challenge: $CHALLENGE"
echo "========================================="

# Run ablation
python colab_ablation_runner.py \\
    --mode $MODE \\
    --challenge $CHALLENGE \\
    --drive-sync

echo "========================================="
echo "Ablation Study Complete"
echo "========================================="

# List results
echo "Results:"
ls -lh ablation_results_c${CHALLENGE}_${MODE}/

# Upload results to Google Drive
echo "Uploading results to Google Drive..."
rclone copy ablation_results_c${CHALLENGE}_${MODE}/ gdrive:EEG_Challenge/ablation_results/ -P

echo "✅ Results uploaded to Google Drive"
ABLATION_SCRIPT

chmod +x /tmp/run_ablation.sh

gcloud compute scp /tmp/run_ablation.sh $INSTANCE_NAME:/tmp/run_ablation.sh \
    --zone=$ZONE \
    --project=$PROJECT_ID

# Run in background with nohup (survives disconnection)
gcloud compute ssh $INSTANCE_NAME \
    --zone=$ZONE \
    --project=$PROJECT_ID \
    --command="nohup bash /tmp/run_ablation.sh > ablation.log 2>&1 &"

echo "✅ Ablation study started in background"
echo ""
echo "📊 To monitor progress:"
echo "   gcloud compute ssh $INSTANCE_NAME --zone=$ZONE --project=$PROJECT_ID"
echo "   tail -f ablation.log"
echo ""
echo "⏰ Estimated time:"
if [ "$MODE" = "quick" ]; then
    echo "   Quick mode: ~6-12 hours"
else
    echo "   Comprehensive mode: ~2-4 days"
fi
echo ""
echo "💡 The VM will continue running even if you disconnect."
echo "   To check status: gcloud compute ssh $INSTANCE_NAME --zone=$ZONE"
echo ""
echo "⚠️  REMEMBER TO DELETE THE VM WHEN DONE:"
echo "   bash gcp_cleanup.sh"
