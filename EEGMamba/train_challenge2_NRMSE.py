"""
Training script for Challenge 2: P-Factor Prediction
CORRECTED VERSION - Uses NRMSE (Normalized RMSE) as official metric

Official Metric (same as Challenge 1):
    score = rmse(y_true, y_pred) / std(y_true)

NOTE: NOT MAE! Both challenges use NRMSE!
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

from preprocessing.preprocessing_hbn import load_hbn_for_challenge2
from models.model_for_challenge2 import Challenge2Model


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
    parser = argparse.ArgumentParser(description='Train Challenge 2: P-Factor Prediction (NRMSE)')

    # Data parameters
    parser.add_argument('--data_dir', type=str, default='data',
                        help='Path to data directory')
    parser.add_argument('--releases', type=str, default='R5',
                        help='Comma-separated releases to use')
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

    # Other parameters
    parser.add_argument('--seed', type=int, default=2025,
                        help='Random seed')
    parser.add_argument('--cuda', type=int, default=0,
                        help='CUDA device')
    parser.add_argument('--num_workers', type=int, default=4,
                        help='Number of data loading workers')
    parser.add_argument('--save_dir', type=str, default='checkpoints/challenge2',
                        help='Directory to save models')

    args = parser.parse_args()

    # Setup
    setup_seed(args.seed)
    device = torch.device(f"cuda:{args.cuda}" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    print(f"\n{'='*60}")
    print(f"CHALLENGE 2: P-Factor Prediction")
    print(f"METRIC: Normalized RMSE (NRMSE) - SAME AS CHALLENGE 1")
    print(f"Formula: RMSE / std(y_true)")
    print(f"NOTE: This is NOT MAE! Both challenges use NRMSE!")
    print(f"{'='*60}\n")

    # Create save directory
    save_dir = Path(args.save_dir)
    save_dir.mkdir(parents=True, exist_ok=True)

    # Parse releases
    releases = [r.strip() for r in args.releases.split(',')]

    # Load data
    print("Loading datasets...")
    datasets = load_hbn_for_challenge2(
        data_dir=Path(args.data_dir),
        releases=releases,
        mini=args.mini,
        seed=args.seed
    )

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

    print(f"Challenge 2 - Train: {len(datasets['train'])}, Val: {len(datasets['val'])}, Test: {len(datasets['test'])}")
    print(f"Train batches: {len(train_loader)}, Val: {len(val_loader)}, Test: {len(test_loader)}")

    # Create model
    print("Creating model...")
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
    criterion = nn.MSELoss()  # CORRECTED: Was L1Loss (MAE), now MSELoss (for RMSE)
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
    best_val_nrmse = float('inf')  # Use NRMSE for model selection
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
            print(f"New best model saved! NRMSE: {best_val_nrmse:.6f}")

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
    print(f"FINAL TEST RESULTS")
    print(f"{'='*60}")
    print(f"Test Loss: {test_metrics['loss']:.6f}")
    print(f"Test RMSE: {test_metrics['rmse']:.6f}")
    print(f"Test NRMSE (OFFICIAL): {test_metrics['nrmse']:.6f}")
    print(f"Target Std: {test_metrics['target_std']:.6f}")
    print(f"{'='*60}\n")

    print(f"Final model saved to {save_dir / 'weights_challenge_2.pt'}")


if __name__ == "__main__":
    main()
