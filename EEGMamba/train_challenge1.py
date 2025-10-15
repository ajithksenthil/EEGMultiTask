"""
Training script for Challenge 1: Response Time Prediction
Cross-task transfer learning from passive tasks to Contrast Change Detection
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

from preprocessing.preprocessing_hbn import load_hbn_for_challenge1
from models.model_for_challenge1 import Challenge1Model


def setup_seed(seed):
    """Set random seeds for reproducibility."""
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    np.random.seed(seed)
    random.seed(seed)
    torch.backends.cudnn.deterministic = True


def train_one_epoch(dataloader, model, criterion, optimizer, device, epoch):
    """Train for one epoch."""
    model.train()
    total_loss = 0.0
    sum_sq_err = 0.0
    n_samples = 0

    progress_bar = tqdm(enumerate(dataloader), total=len(dataloader))

    for batch_idx, batch in progress_bar:
        # Get data
        X, y = batch[0], batch[1]
        X = X.to(device).float()
        y = y.to(device).float().unsqueeze(1)

        # Forward pass
        optimizer.zero_grad()
        preds = model(X)
        loss = criterion(preds, y)

        # Backward pass
        loss.backward()
        optimizer.step()

        # Metrics
        total_loss += loss.item()
        preds_flat = preds.detach().view(-1)
        y_flat = y.detach().view(-1)
        sum_sq_err += torch.sum((preds_flat - y_flat) ** 2).item()
        n_samples += y_flat.numel()

        # Progress
        running_rmse = (sum_sq_err / max(n_samples, 1)) ** 0.5
        progress_bar.set_description(
            f"Epoch {epoch}, Loss: {loss.item():.6f}, RMSE: {running_rmse:.6f}"
        )

    avg_loss = total_loss / len(dataloader)
    rmse = (sum_sq_err / max(n_samples, 1)) ** 0.5
    return avg_loss, rmse


@torch.no_grad()
def evaluate(dataloader, model, criterion, device):
    """Evaluate the model."""
    model.eval()
    total_loss = 0.0
    sum_sq_err = 0.0
    n_samples = 0

    for batch in tqdm(dataloader, desc="Evaluating"):
        X, y = batch[0], batch[1]
        X = X.to(device).float()
        y = y.to(device).float().unsqueeze(1)

        preds = model(X)
        loss = criterion(preds, y).item()
        total_loss += loss

        preds_flat = preds.view(-1)
        y_flat = y.view(-1)
        sum_sq_err += torch.sum((preds_flat - y_flat) ** 2).item()
        n_samples += y_flat.numel()

    avg_loss = total_loss / len(dataloader)
    rmse = (sum_sq_err / max(n_samples, 1)) ** 0.5
    return avg_loss, rmse


def main():
    parser = argparse.ArgumentParser(description='Train Challenge 1: Response Time Prediction')

    # Data parameters
    parser.add_argument('--data_dir', type=str, default='data',
                        help='Path to data directory')
    parser.add_argument('--release', type=str, default='R5',
                        help='Release to use (R1-R11)')
    parser.add_argument('--mini', type=bool, default=True,
                        help='Use mini version for testing')

    # Model parameters
    parser.add_argument('--n_layer', type=int, default=12,
                        help='Number of Mamba layers')
    parser.add_argument('--d_model', type=int, default=200,
                        help='Model dimension')
    parser.add_argument('--use_pretrained', type=bool, default=True,
                        help='Use pretrained EEGMamba weights')
    parser.add_argument('--pretrained_path', type=str,
                        default='pretrained_weights/pretrained_EEGMamba.pth',
                        help='Path to pretrained weights')

    # Training parameters
    parser.add_argument('--batch_size', type=int, default=128,
                        help='Batch size')
    parser.add_argument('--epochs', type=int, default=100,
                        help='Number of epochs')
    parser.add_argument('--lr', type=float, default=1e-3,
                        help='Learning rate')
    parser.add_argument('--weight_decay', type=float, default=1e-5,
                        help='Weight decay')
    parser.add_argument('--dropout', type=float, default=0.3,
                        help='Dropout rate')
    parser.add_argument('--early_stopping_patience', type=int, default=50,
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
    parser.add_argument('--save_dir', type=str, default='checkpoints/challenge1',
                        help='Directory to save models')

    args = parser.parse_args()

    # Setup
    setup_seed(args.seed)
    device = torch.device(f"cuda:{args.cuda}" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    # Create save directory
    save_dir = Path(args.save_dir)
    save_dir.mkdir(parents=True, exist_ok=True)

    # Load data
    print("Loading datasets...")
    datasets = load_hbn_for_challenge1(
        data_dir=Path(args.data_dir),
        release=args.release,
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

    print(f"Train batches: {len(train_loader)}, Val: {len(val_loader)}, Test: {len(test_loader)}")

    # Create model
    print("Creating model...")
    model = Challenge1Model(
        n_channels=129,
        n_times=200,
        sfreq=100,
        d_model=args.d_model,
        n_layer=args.n_layer,
        use_pretrained=args.use_pretrained,
        pretrained_path=args.pretrained_path if args.use_pretrained else None,
        dropout=args.dropout
    ).to(device)

    print(f"Model has {sum(p.numel() for p in model.parameters())} parameters")

    # Setup training
    criterion = nn.MSELoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=args.weight_decay)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=args.epochs)

    # Training loop
    best_val_rmse = float('inf')
    best_state = None
    best_epoch = 0
    epochs_no_improve = 0

    print("Starting training...")
    for epoch in range(1, args.epochs + 1):
        print(f"\nEpoch {epoch}/{args.epochs}")

        # Train
        train_loss, train_rmse = train_one_epoch(
            train_loader, model, criterion, optimizer, device, epoch
        )

        # Validate
        val_loss, val_rmse = evaluate(val_loader, model, criterion, device)

        # Step scheduler
        scheduler.step()

        print(f"Train Loss: {train_loss:.6f}, Train RMSE: {train_rmse:.6f}")
        print(f"Val Loss: {val_loss:.6f}, Val RMSE: {val_rmse:.6f}")

        # Early stopping
        if val_rmse < best_val_rmse - args.min_delta:
            best_val_rmse = val_rmse
            best_state = copy.deepcopy(model.state_dict())
            best_epoch = epoch
            epochs_no_improve = 0

            # Save best model
            torch.save(best_state, save_dir / 'best_model.pt')
            print(f"New best model saved! RMSE: {best_val_rmse:.6f}")
        else:
            epochs_no_improve += 1
            if epochs_no_improve >= args.early_stopping_patience:
                print(f"\nEarly stopping at epoch {epoch}")
                print(f"Best Val RMSE: {best_val_rmse:.6f} (epoch {best_epoch})")
                break

    # Load best model and evaluate on test set
    if best_state is not None:
        model.load_state_dict(best_state)

    print("\nEvaluating on test set...")
    test_loss, test_rmse = evaluate(test_loader, model, criterion, device)
    print(f"Test Loss: {test_loss:.6f}, Test RMSE: {test_rmse:.6f}")

    # Save final model
    torch.save(model.state_dict(), save_dir / 'weights_challenge_1.pt')
    print(f"Final model saved to {save_dir / 'weights_challenge_1.pt'}")


if __name__ == '__main__':
    main()
