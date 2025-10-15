#!/bin/bash
# Deploy EEGMamba to Google Cloud Platform for training
# Usage: ./deploy_to_cloud.sh [create|upload|train|download|cleanup]

set -e  # Exit on error

# Configuration
PROJECT_ID="${GCP_PROJECT_ID:-eegmamba-project}"
INSTANCE_NAME="eegmamba-gpu"
ZONE="us-central1-a"
MACHINE_TYPE="n1-standard-4"
GPU_TYPE="nvidia-tesla-t4"
GPU_COUNT=1
DISK_SIZE="100GB"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Helper functions
info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1"
    exit 1
}

check_gcloud() {
    if ! command -v gcloud &> /dev/null; then
        error "gcloud CLI not found. Install from: https://cloud.google.com/sdk/docs/install"
    fi
}

create_instance() {
    info "Creating GPU instance: $INSTANCE_NAME"

    gcloud compute instances create $INSTANCE_NAME \
        --project=$PROJECT_ID \
        --zone=$ZONE \
        --machine-type=$MACHINE_TYPE \
        --accelerator=type=$GPU_TYPE,count=$GPU_COUNT \
        --image-family=pytorch-latest-gpu \
        --image-project=deeplearning-platform-release \
        --boot-disk-size=$DISK_SIZE \
        --boot-disk-type=pd-ssd \
        --maintenance-policy=TERMINATE \
        --metadata="install-nvidia-driver=True" \
        --scopes=https://www.googleapis.com/auth/cloud-platform

    info "Waiting for instance to start..."
    sleep 30

    info "Instance created successfully!"
    info "Connect with: gcloud compute ssh $INSTANCE_NAME --zone=$ZONE"
}

upload_code() {
    info "Uploading code to instance..."

    # Create tarball
    tar -czf /tmp/eegmamba_code.tar.gz \
        --exclude='venv' \
        --exclude='mamba_source' \
        --exclude='*.pyc' \
        --exclude='__pycache__' \
        --exclude='.git' \
        -C /Users/ajithsenthil/Desktop EEGMultiTask

    # Upload
    gcloud compute scp /tmp/eegmamba_code.tar.gz \
        $INSTANCE_NAME:~/ \
        --zone=$ZONE

    # Extract on remote
    gcloud compute ssh $INSTANCE_NAME --zone=$ZONE --command="
        tar -xzf eegmamba_code.tar.gz
        cd EEGMultiTask
        echo '✓ Code uploaded and extracted'
    "

    rm /tmp/eegmamba_code.tar.gz
    info "Code uploaded successfully!"
}

setup_environment() {
    info "Setting up environment on instance..."

    gcloud compute ssh $INSTANCE_NAME --zone=$ZONE --command="
        cd EEGMultiTask

        # Create virtual environment
        python3 -m venv venv
        source venv/bin/activate

        # Upgrade pip
        pip install --upgrade pip setuptools wheel

        # Install PyTorch with CUDA
        pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

        # Install Mamba
        pip install mamba-ssm causal-conv1d

        # Install other requirements
        pip install -r requirements.txt

        # Verify
        python -c 'import torch; print(f\"CUDA available: {torch.cuda.is_available()}\")'
        python -c 'from mamba_ssm.modules.mamba2 import Mamba2; print(\"Mamba imported!\")'

        echo '✓ Environment setup complete'
    "

    info "Environment ready!"
}

upload_data() {
    info "Uploading data to instance..."
    warn "This may take a while depending on data size..."

    # Check if data directory exists
    if [ ! -d "/Users/ajithsenthil/Desktop/EEGMultiTask/data" ]; then
        error "Data directory not found at /Users/ajithsenthil/Desktop/EEGMultiTask/data"
    fi

    gcloud compute scp --recurse \
        /Users/ajithsenthil/Desktop/EEGMultiTask/data \
        $INSTANCE_NAME:~/EEGMultiTask/ \
        --zone=$ZONE

    info "Data uploaded successfully!"
}

start_training() {
    info "Starting training on instance..."

    local CHALLENGE=${1:-1}

    if [ "$CHALLENGE" == "1" ]; then
        info "Training Challenge 1..."
        gcloud compute ssh $INSTANCE_NAME --zone=$ZONE --command="
            cd EEGMultiTask/EEGMamba
            source ../venv/bin/activate

            # Start training in tmux session
            tmux new-session -d -s training '
                python train_challenge1.py \
                    --data_dir ../data \
                    --release R5 \
                    --batch_size 128 \
                    --epochs 100 \
                    --n_layer 12 \
                    --cuda 0 \
                    --use_pretrained True 2>&1 | tee training_challenge1.log
            '

            echo '✓ Training started in tmux session: training'
            echo 'Attach with: tmux attach -t training'
        "
    else
        info "Training Challenge 2..."
        gcloud compute ssh $INSTANCE_NAME --zone=$ZONE --command="
            cd EEGMultiTask/EEGMamba
            source ../venv/bin/activate

            tmux new-session -d -s training '
                python train_challenge2.py \
                    --data_dir ../data \
                    --releases R5 \
                    --batch_size 128 \
                    --epochs 50 \
                    --n_layer 12 \
                    --cuda 0 2>&1 | tee training_challenge2.log
            '

            echo '✓ Training started in tmux session: training'
            echo 'Attach with: tmux attach -t training'
        "
    fi

    info "Training started! Monitor with: ./deploy_to_cloud.sh monitor"
}

monitor_training() {
    info "Connecting to instance to monitor training..."
    info "Use 'tmux attach -t training' to see training progress"
    info "Press Ctrl+B then D to detach from tmux"

    gcloud compute ssh $INSTANCE_NAME --zone=$ZONE
}

download_weights() {
    info "Downloading trained weights..."

    gcloud compute scp --recurse \
        $INSTANCE_NAME:~/EEGMultiTask/EEGMamba/checkpoints \
        /Users/ajithsenthil/Desktop/EEGMultiTask/EEGMamba/ \
        --zone=$ZONE

    info "Weights downloaded to: /Users/ajithsenthil/Desktop/EEGMultiTask/EEGMamba/checkpoints"
}

stop_instance() {
    info "Stopping instance (will stop billing)..."
    gcloud compute instances stop $INSTANCE_NAME --zone=$ZONE
    info "Instance stopped. Restart with: ./deploy_to_cloud.sh start"
}

start_instance() {
    info "Starting instance..."
    gcloud compute instances start $INSTANCE_NAME --zone=$ZONE
    info "Instance started!"
}

delete_instance() {
    warn "This will permanently delete the instance and all data on it!"
    read -p "Are you sure? (yes/no): " confirm

    if [ "$confirm" == "yes" ]; then
        gcloud compute instances delete $INSTANCE_NAME --zone=$ZONE
        info "Instance deleted"
    else
        info "Cancelled"
    fi
}

show_status() {
    info "Instance status:"
    gcloud compute instances list --filter="name=$INSTANCE_NAME"

    info "\nEstimated costs:"
    echo "T4 GPU + n1-standard-4: ~\$0.50/hour"
    echo "100GB SSD: ~\$0.17/day"
}

show_help() {
    cat << EOF
Deploy and manage EEGMamba training on Google Cloud Platform

Usage: $0 [command]

Commands:
    setup           Full setup: create instance, upload code, setup environment
    create          Create GPU instance
    upload          Upload code to existing instance
    upload-data     Upload data to instance
    setup-env       Setup Python environment on instance

    train1          Start training Challenge 1
    train2          Start training Challenge 2
    monitor         SSH into instance to monitor training

    download        Download trained weights

    start           Start stopped instance
    stop            Stop instance (saves money)
    delete          Delete instance
    status          Show instance status and costs

    help            Show this help message

Examples:
    # First time setup
    $0 setup
    $0 upload-data
    $0 train1

    # Monitor training
    $0 monitor

    # Download results
    $0 download

    # When done
    $0 stop  # or 'delete' to remove completely

Environment variables:
    GCP_PROJECT_ID  Your GCP project ID (default: eegmamba-project)

EOF
}

# Main command dispatcher
main() {
    check_gcloud

    case "${1:-help}" in
        setup)
            create_instance
            sleep 10
            upload_code
            setup_environment
            info "Setup complete! Next: upload data with './deploy_to_cloud.sh upload-data'"
            ;;
        create)
            create_instance
            ;;
        upload)
            upload_code
            ;;
        upload-data)
            upload_data
            ;;
        setup-env)
            setup_environment
            ;;
        train1)
            start_training 1
            ;;
        train2)
            start_training 2
            ;;
        monitor)
            monitor_training
            ;;
        download)
            download_weights
            ;;
        start)
            start_instance
            ;;
        stop)
            stop_instance
            ;;
        delete)
            delete_instance
            ;;
        status)
            show_status
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            error "Unknown command: $1. Run '$0 help' for usage."
            ;;
    esac
}

main "$@"
