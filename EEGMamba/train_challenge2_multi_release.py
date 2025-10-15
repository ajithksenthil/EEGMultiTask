"""
Training script for Challenge 2: P-Factor Prediction (Multi-Release, Multi-Task)
Uses all available CCD + SyS data from multiple mini releases (R1-R11)

Official Metric: NRMSE = rmse(y_true, y_pred) / std(y_true)

Expected: ~880 total recordings from 11 mini releases (CCD + SyS)
"""

import argparse
import random
import numpy as np
import torch
import torch.nn as nn
from pathlib import Path
from torch.utils.data import DataLoader
from tqdm import tqdm
import copy

from preprocessing.preprocessing_hbn import load_hbn_for_challenge2_multi_task
from models.model_for_challenge2 import Challenge2Model
from augmentation.augmented_dataset import wrap_datasets_with_augmentation


def setup_seed(seed):
    """Set random seeds for reproducibility."""
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    np.random.seed(seed)
    random.seed(seed)
    torch.backends.cudnn.deterministic = True


def train_one_epoch(dataloader, model, criterion, optimizer, device, epoch):
    """Train for one epoch and return metrics including NRMSE."""
    model.train()
    total_loss = 0.0
    all_preds = []
    all_targets = []

    progress_bar = tqdm(enumerate(dataloader), total=len(dataloader))

    for batch_idx, batch in progress_bar:
        # Get data - Challenge 2 returns (X, y, crop_inds, infos)
        X, y, crop_inds, infos = batch
        X = X.to(device).float()
        y = y.to(device).float().unsqueeze(1)

        # Forward pass
        optimizer.zero_grad()
        preds = model(X)
        loss = criterion(preds, y)

        # Backward pass
        loss.backward()
        optimizer.step()

        # Collect for metrics
        total_loss += loss.item()
        all_preds.append(preds.detach().cpu().numpy())
        all_targets.append(y.detach().cpu().numpy())

        # Show running metrics
        if (batch_idx + 1) % 10 == 0 or batch_idx == 0:
            temp_preds = np.concatenate(all_preds).flatten()
            temp_targets = np.concatenate(all_targets).flatten()
            temp_rmse = np.sqrt(np.mean((temp_preds - temp_targets) ** 2))
            temp_std = np.std(temp_targets)
            temp_nrmse = temp_rmse / temp_std if temp_std > 0 else float('inf')

            progress_bar.set_description(
                f"Epoch {epoch}, Loss: {loss.item():.6f}, "
                f"RMSE: {temp_rmse:.6f}, NRMSE: {temp_nrmse:.6f}"
            )

    # Final metrics for epoch
    all_preds = np.concatenate(all_preds).flatten()
    all_targets = np.concatenate(all_targets).flatten()

    # RMSE
    rmse = np.sqrt(np.mean((all_preds - all_targets) ** 2))

    # NRMSE (OFFICIAL METRIC)
    target_std = np.std(all_targets)
    nrmse = rmse / target_std if target_std > 0 else float('inf')

    avg_loss = total_loss / len(dataloader)

    return {
        'loss': avg_loss,
        'rmse': rmse,
        'nrmse': nrmse,  # THIS IS THE COMPETITION METRIC
        'target_std': target_std,
        'target_mean': np.mean(all_targets)
    }


@torch.no_grad()
def evaluate(dataloader, model, criterion, device):
    """Evaluate the model and return metrics including NRMSE."""
    model.eval()
    total_loss = 0.0
    all_preds = []
    all_targets = []

    for batch in tqdm(dataloader, desc="Evaluating"):
        # Get data - Challenge 2 returns (X, y, crop_inds, infos)
        X, y, crop_inds, infos = batch
        X = X.to(device).float()
        y = y.to(device).float().unsqueeze(1)

        preds = model(X)
        loss = criterion(preds, y).item()
        total_loss += loss

        all_preds.append(preds.cpu().numpy())
        all_targets.append(y.cpu().numpy())

    # Concatenate all predictions and targets
    all_preds = np.concatenate(all_preds).flatten()
    all_targets = np.concatenate(all_targets).flatten()

    # RMSE
    rmse = np.sqrt(np.mean((all_preds - all_targets) ** 2))

    # NRMSE (OFFICIAL METRIC)
    target_std = np.std(all_targets)
    nrmse = rmse / target_std if target_std > 0 else float('inf')

    avg_loss = total_loss / len(dataloader)

    return {
        'loss': avg_loss,
        'rmse': rmse,
        'nrmse': nrmse,  # THIS IS THE COMPETITION METRIC
        'target_std': target_std,
        'target_mean': np.mean(all_targets),
        'target_min': np.min(all_targets),
        'target_max': np.max(all_targets)
    }


def main():
    parser = argparse.ArgumentParser(description='Train Challenge 2 (Multi-Release, Multi-Task): P-Factor Prediction')

    # Data parameters
    parser.add_argument('--data_dir', type=str, default='data',
                        help='Path to data directory')
    parser.add_argument('--releases', type=str, default='R1,R2,R3,R4,R5,R6,R7,R8,R9,R10,R11',
                        help='Comma-separated list of releases to use (default: all R1-R11)')
    parser.add_argument('--tasks', type=str, default='contrastChangeDetection,symbolSearch',
                        help='Comma-separated list of tasks (default: CCD,SyS for mini)')
    parser.add_argument('--mini', type=bool, default=True,
                        help='Use mini version for testing')

    # Model parameters
    parser.add_argument('--n_layer', type=int, default=12,
                        help='Number of Mamba layers')
    parser.add_argument('--d_model', type=int, default=200,
                        help='Model dimension')
    parser.add_argument('--use_pretrained', type=bool, default=False,
                        help='Use pretrained EEGMamba weights')
    parser.add_argument('--pretrained_path', type=str,
                        default='pretrained_weights/pretrained_EEGMamba.pth',
                        help='Path to pretrained weights')

    # Training parameters
    parser.add_argument('--batch_size', type=int, default=128,
                        help='Batch size')
    parser.add_argument('--epochs', type=int, default=50,
                        help='Number of epochs')
    parser.add_argument('--lr', type=float, default=2e-3,
                        help='Learning rate')
    parser.add_argument('--weight_decay', type=float, default=1e-5,
                        help='Weight decay')
    parser.add_argument('--dropout', type=float, default=0.3,
                        help='Dropout rate')
    parser.add_argument('--early_stopping_patience', type=int, default=25,
                        help='Early stopping patience')
    parser.add_argument('--min_delta', type=float, default=1e-4,
                        help='Minimum improvement for early stopping')

    # Augmentation parameters (ABLATION STUDY)
    parser.add_argument('--augmentation', type=str, default='none',
                        choices=['none', 'light', 'medium', 'heavy', 'recommended'],
                        help='Data augmentation level (none/light/medium/heavy/recommended)')
    parser.add_argument('--experiment_name', type=str, default='baseline',
                        help='Experiment name for tracking ablation results')

    # Other parameters
    parser.add_argument('--seed', type=int, default=2025,
                        help='Random seed')
    parser.add_argument('--cuda', type=int, default=0,
                        help='CUDA device')
    parser.add_argument('--num_workers', type=int, default=4,
                        help='Number of data loading workers')
    parser.add_argument('--save_dir', type=str, default='checkpoints/challenge2_phase1',
                        help='Directory to save models')

    args = parser.parse_args()

    # Setup
    setup_seed(args.seed)
    device = torch.device(f"cuda:{args.cuda}" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    print(f"\n{'='*60}")
    print(f"CHALLENGE 2: P-Factor Prediction (Multi-Release, Multi-Task)")
    print(f"EXPERIMENT: {args.experiment_name}")
    print(f"AUGMENTATION: {args.augmentation}")
    print(f"METRIC: Normalized RMSE (NRMSE)")
    print(f"Formula: RMSE / std(y_true)")
    print(f"{'='*60}\n")

    # Create save directory
    save_dir = Path(args.save_dir)
    save_dir.mkdir(parents=True, exist_ok=True)

    # Parse releases and tasks
    releases = [r.strip() for r in args.releases.split(',')]
    tasks = [t.strip() for t in args.tasks.split(',')]
    print(f"Loading data from {len(releases)} releases, {len(tasks)} tasks")
    print(f"  Releases: {', '.join(releases)}")
    print(f"  Tasks: {', '.join(tasks)}")

    # Load data using multi-release, multi-task function
    print("\nLoading datasets...")
    datasets = load_hbn_for_challenge2_multi_task(
        data_dir=Path(args.data_dir),
        releases=releases,
        tasks=tasks,
        mini=args.mini,
        seed=args.seed
    )

    # Apply augmentation wrapper
    if args.augmentation != 'none':
        print(f"\nApplying {args.augmentation} augmentation...")
        datasets = wrap_datasets_with_augmentation(datasets, args.augmentation)
    else:
        print("\nNo augmentation applied (baseline)")

    # Create dataloaders
    train_loader = DataLoader(
        datasets['train'],
        batch_size=args.batch_size,
        shuffle=True,
        num_workers=args.num_workers
    )
    val_loader = DataLoader(
        datasets['val'],
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=args.num_workers
    )
    test_loader = DataLoader(
        datasets['test'],
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=args.num_workers
    )

    print(f"\nDataset sizes:")
    print(f"  Train: {len(datasets['train'])} windows")
    print(f"  Val: {len(datasets['val'])} windows")
    print(f"  Test: {len(datasets['test'])} windows")
    print(f"  Train batches: {len(train_loader)}, Val: {len(val_loader)}, Test: {len(test_loader)}")

    # Create model
    print("\nCreating model...")
    model = Challenge2Model(
        n_channels=129,
        n_times=200,
        sfreq=100,
        d_model=args.d_model,
        n_layer=args.n_layer,
        use_pretrained=args.use_pretrained,
        pretrained_path=args.pretrained_path if args.use_pretrained else None,
        dropout=args.dropout
    ).to(device)

    # Count parameters
    total_params = sum(p.numel() for p in model.parameters())
    print(f"Model has {total_params:,} parameters")

    # Setup training - USE MSELoss, NOT L1Loss!
    criterion = nn.MSELoss()  # For RMSE/NRMSE
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=args.lr,
        weight_decay=args.weight_decay
    )
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
        optimizer,
        T_max=args.epochs - 1
    )

    # Training loop
    print("\nStarting training...")
    best_val_nrmse = float('inf')
    best_epoch = 0
    patience_counter = 0

    for epoch in range(1, args.epochs + 1):
        print(f"\nEpoch {epoch}/{args.epochs}")

        # Train
        train_metrics = train_one_epoch(
            train_loader, model, criterion, optimizer, device, epoch
        )

        # Validate
        val_metrics = evaluate(val_loader, model, criterion, device)

        # Step scheduler
        scheduler.step()

        # Print metrics
        print(f"Train Loss: {train_metrics['loss']:.6f}, "
              f"RMSE: {train_metrics['rmse']:.6f}, "
              f"NRMSE: {train_metrics['nrmse']:.6f}")
        print(f"Val Loss: {val_metrics['loss']:.6f}, "
              f"RMSE: {val_metrics['rmse']:.6f}, "
              f"NRMSE: {val_metrics['nrmse']:.6f}")
        print(f"Target stats - Mean: {val_metrics['target_mean']:.3f}, "
              f"Std: {val_metrics['target_std']:.3f}, "
              f"Range: [{val_metrics['target_min']:.3f}, {val_metrics['target_max']:.3f}]")

        # Model selection based on NRMSE (official metric)
        if val_metrics['nrmse'] < best_val_nrmse - args.min_delta:
            best_val_nrmse = val_metrics['nrmse']
            best_epoch = epoch
            patience_counter = 0

            # Save best model
            torch.save(model.state_dict(), save_dir / 'weights_challenge_2.pt')
            print(f"✅ New best model saved! NRMSE: {best_val_nrmse:.6f}")

        else:
            patience_counter += 1
            if patience_counter >= args.early_stopping_patience:
                print(f"\nEarly stopping at epoch {epoch}")
                print(f"Best Val NRMSE: {best_val_nrmse:.6f} (epoch {best_epoch})")
                break

    # Final evaluation on test set
    print("\nEvaluating on test set...")
    model.load_state_dict(torch.load(save_dir / 'weights_challenge_2.pt'))
    test_metrics = evaluate(test_loader, model, criterion, device)

    print(f"\n{'='*60}")
    print(f"FINAL TEST RESULTS (Challenge 2 - Multi-Release, Multi-Task)")
    print(f"{'='*60}")
    print(f"Test Loss: {test_metrics['loss']:.6f}")
    print(f"Test RMSE: {test_metrics['rmse']:.6f}")
    print(f"Test NRMSE (OFFICIAL): {test_metrics['nrmse']:.6f}")
    print(f"Target Std: {test_metrics['target_std']:.6f}")
    print(f"{'='*60}\n")

    # Performance assessment
    if test_metrics['nrmse'] < 0.65:
        print("🎉 EXCELLENT performance! (NRMSE < 0.65)")
    elif test_metrics['nrmse'] < 0.80:
        print("✅ GOOD performance! (NRMSE < 0.80)")
    elif test_metrics['nrmse'] < 1.0:
        print("⚠️ MODERATE performance (better than baseline)")
    else:
        print("❌ Performance needs improvement (worse than baseline)")

    print(f"\nFinal model saved to {save_dir / 'weights_challenge_2.pt'}")
    print(f"Best epoch: {best_epoch}, Best Val NRMSE: {best_val_nrmse:.6f}")


if __name__ == "__main__":
    main()
