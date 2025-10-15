#!/bin/bash

################################################################################
# GCP Cleanup Script
#
# Safely shuts down and deletes GCP VM after backing up results
#
# Usage:
#   bash gcp_cleanup.sh
#
################################################################################

set -e

# Configuration
PROJECT_ID="eeg-challenge-project"
ZONE="us-central1-a"
INSTANCE_NAME="eeg-ablation-vm"

echo "========================================="
echo "GCP VM Cleanup"
echo "========================================="
echo "Instance: $INSTANCE_NAME"
echo "========================================="

# Check if instance exists
if ! gcloud compute instances describe $INSTANCE_NAME --zone=$ZONE --project=$PROJECT_ID &> /dev/null; then
    echo "❌ Instance $INSTANCE_NAME does not exist"
    exit 1
fi

# Backup results before deletion
echo -e "\n📥 Backing up results..."

mkdir -p ./gcp_backup

gcloud compute scp --recurse \
    $INSTANCE_NAME:~/EEGMultiTask/ablation_results* \
    ./gcp_backup/ \
    --zone=$ZONE \
    --project=$PROJECT_ID \
    || echo "⚠️  No results to backup (may not exist yet)"

gcloud compute scp \
    $INSTANCE_NAME:~/ablation.log \
    ./gcp_backup/ \
    --zone=$ZONE \
    --project=$PROJECT_ID \
    || echo "⚠️  No log file to backup"

echo "✅ Backup complete: ./gcp_backup/"

# Confirm deletion
read -p "⚠️  Delete instance $INSTANCE_NAME? This cannot be undone. (yes/no): " confirm

if [ "$confirm" != "yes" ]; then
    echo "Cancelled."
    exit 0
fi

# Delete instance
echo -e "\n🗑️  Deleting instance..."

gcloud compute instances delete $INSTANCE_NAME \
    --zone=$ZONE \
    --project=$PROJECT_ID \
    --quiet

echo "✅ Instance deleted"
echo ""
echo "💰 Cost savings: No more charges for this VM"
echo "📊 Results backed up to: ./gcp_backup/"
echo ""
echo "========================================="
echo "Cleanup Complete"
echo "========================================="
