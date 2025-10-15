"""
Training script for Challenge 2: Externalizing Prediction
Predicting externalizing behavior from EEG recordings
"""

import argparse
import random
import numpy as np
import torch
import torch.nn as nn
from pathlib import Path
from torch.utils.data import DataLoader, random_split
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
    """Train for one epoch."""
    model.train()
    total_loss = 0.0
    n_batches = 0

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

        # Metrics
        total_loss += loss.item()
        n_batches += 1

        # Progress
        progress_bar.set_description(
            f"Epoch {epoch}, Batch {batch_idx+1}/{len(dataloader)}, Loss: {loss.item():.6f}"
        )

    avg_loss = total_loss / n_batches if n_batches > 0 else 0.0
    return avg_loss


@torch.no_grad()
def evaluate(dataloader, model, criterion, device):
    """Evaluate the model."""
    model.eval()
    total_loss = 0.0
    n_batches = 0

    for batch in tqdm(dataloader, desc="Evaluating"):
        X, y, crop_inds, infos = batch
        X = X.to(device).float()
        y = y.to(device).float().unsqueeze(1)

        preds = model(X)
        loss = criterion(preds, y).item()
        total_loss += loss
        n_batches += 1

    avg_loss = total_loss / n_batches if n_batches > 0 else 0.0
    return avg_loss


def main():
    parser = argparse.ArgumentParser(description='Train Challenge 2: Externalizing Prediction')

    # Data parameters
    parser.add_argument('--data_dir', type=str, default='data',
                        help='Path to data directory')
    parser.add_argument('--releases', type=str, nargs='+', default=['R5'],
                        help='Releases to use (R1-R11)')
    parser.add_argument('--mini', type=bool, default=True,
                        help='Use mini version for testing')
    parser.add_argument('--val_split', type=float, default=0.1,
                        help='Validation split fraction')
    parser.add_argument('--test_split', type=float, default=0.1,
                        help='Test split fraction')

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
    parser.add_argument('--epochs', type=int, default=50,
                        help='Number of epochs')
    parser.add_argument('--lr', type=float, default=2e-3,
                        help='Learning rate')
    parser.add_argument('--weight_decay', type=float, default=1e-5,
                        help='Weight decay')
    parser.add_argument('--dropout', type=float, default=0.3,
                        help='Dropout rate')
    parser.add_argument('--early_stopping_patience', type=int, default=20,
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

    # Create save directory
    save_dir = Path(args.save_dir)
    save_dir.mkdir(parents=True, exist_ok=True)

    # Load data
    print("Loading datasets...")
    dataset = load_hbn_for_challenge2(
        data_dir=Path(args.data_dir),
        release_list=args.releases,
        mini=args.mini
    )

    # Split dataset
    total_size = len(dataset)
    test_size = int(args.test_split * total_size)
    val_size = int(args.val_split * total_size)
    train_size = total_size - test_size - val_size

    train_dataset, val_dataset, test_dataset = random_split(
        dataset,
        [train_size, val_size, test_size],
        generator=torch.Generator().manual_seed(args.seed)
    )

    print(f"Dataset sizes - Train: {len(train_dataset)}, Val: {len(val_dataset)}, Test: {len(test_dataset)}")

    # Create dataloaders
    train_loader = DataLoader(
        train_dataset,
        batch_size=args.batch_size,
        shuffle=True,
        num_workers=args.num_workers
    )
    val_loader = DataLoader(
        val_dataset,
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=args.num_workers
    )
    test_loader = DataLoader(
        test_dataset,
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=args.num_workers
    )

    print(f"Batches - Train: {len(train_loader)}, Val: {len(val_loader)}, Test: {len(test_loader)}")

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

    print(f"Model has {sum(p.numel() for p in model.parameters())} parameters")

    # Setup training (L1 loss for Challenge 2)
    criterion = nn.L1Loss()
    optimizer = torch.optim.Adamax(model.parameters(), lr=args.lr)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=args.epochs)

    # Training loop
    best_val_loss = float('inf')
    best_state = None
    best_epoch = 0
    epochs_no_improve = 0

    print("Starting training...")
    for epoch in range(1, args.epochs + 1):
        print(f"\nEpoch {epoch}/{args.epochs}")

        # Train
        train_loss = train_one_epoch(
            train_loader, model, criterion, optimizer, device, epoch
        )

        # Validate
        val_loss = evaluate(val_loader, model, criterion, device)

        # Step scheduler
        scheduler.step()

        print(f"Train Loss (MAE): {train_loss:.6f}")
        print(f"Val Loss (MAE): {val_loss:.6f}")

        # Early stopping
        if val_loss < best_val_loss - args.min_delta:
            best_val_loss = val_loss
            best_state = copy.deepcopy(model.state_dict())
            best_epoch = epoch
            epochs_no_improve = 0

            # Save best model
            torch.save(best_state, save_dir / 'best_model.pt')
            print(f"New best model saved! MAE: {best_val_loss:.6f}")
        else:
            epochs_no_improve += 1
            if epochs_no_improve >= args.early_stopping_patience:
                print(f"\nEarly stopping at epoch {epoch}")
                print(f"Best Val MAE: {best_val_loss:.6f} (epoch {best_epoch})")
                break

    # Load best model and evaluate on test set
    if best_state is not None:
        model.load_state_dict(best_state)

    print("\nEvaluating on test set...")
    test_loss = evaluate(test_loader, model, criterion, device)
    print(f"Test Loss (MAE): {test_loss:.6f}")

    # Save final model
    torch.save(model.state_dict(), save_dir / 'weights_challenge_2.pt')
    print(f"Final model saved to {save_dir / 'weights_challenge_2.pt'}")


if __name__ == '__main__':
    main()
