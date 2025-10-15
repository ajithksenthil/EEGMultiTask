"""
Inference script for Challenge 2: P-Factor Prediction
Loads trained model and generates predictions on test data
"""

import argparse
import numpy as np
import torch
import pandas as pd
from pathlib import Path
from torch.utils.data import DataLoader
from tqdm import tqdm

from preprocessing.preprocessing_hbn import load_hbn_for_challenge2_multi_task
from models.model_for_challenge2 import Challenge2Model


def setup_seed(seed):
    """Set random seeds for reproducibility."""
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    np.random.seed(seed)
    torch.backends.cudnn.deterministic = True


@torch.no_grad()
def generate_predictions(dataloader, model, device):
    """Generate predictions for all samples."""
    model.eval()
    all_preds = []
    all_targets = []
    all_indices = []

    for batch_idx, batch in enumerate(tqdm(dataloader, desc="Generating predictions")):
        # Get data - Challenge 2 returns (X, y, crop_inds, infos)
        X, y, crop_inds, infos = batch
        X = X.to(device).float()

        # Predict
        preds = model(X)

        all_preds.append(preds.cpu().numpy())
        all_targets.append(y.numpy())

        # Track sample indices
        batch_size = X.shape[0]
        start_idx = batch_idx * dataloader.batch_size
        all_indices.extend(range(start_idx, start_idx + batch_size))

    # Concatenate all predictions
    all_preds = np.concatenate(all_preds).flatten()
    all_targets = np.concatenate(all_targets).flatten()

    return all_preds, all_targets, all_indices[:len(all_preds)]


def main():
    parser = argparse.ArgumentParser(description='Generate predictions for Challenge 2')

    # Model parameters
    parser.add_argument('--model_path', type=str, required=True,
                        help='Path to trained model weights')
    parser.add_argument('--data_dir', type=str, default='data',
                        help='Path to data directory')
    parser.add_argument('--releases', type=str, default='R1,R2,R3,R4,R5,R6,R7,R8,R9,R10,R11',
                        help='Comma-separated releases')
    parser.add_argument('--tasks', type=str, default='contrastChangeDetection,symbolSearch',
                        help='Comma-separated tasks')
    parser.add_argument('--mini', type=bool, default=True,
                        help='Use mini version')
    parser.add_argument('--output_file', type=str, default='challenge2_predictions.csv',
                        help='Output CSV file for predictions')

    # Model architecture parameters (must match training)
    parser.add_argument('--n_layer', type=int, default=12,
                        help='Number of Mamba layers')
    parser.add_argument('--d_model', type=int, default=200,
                        help='Model dimension')
    parser.add_argument('--dropout', type=float, default=0.3,
                        help='Dropout rate')

    # Other parameters
    parser.add_argument('--batch_size', type=int, default=128,
                        help='Batch size for inference')
    parser.add_argument('--seed', type=int, default=2025,
                        help='Random seed')
    parser.add_argument('--cuda', type=int, default=0,
                        help='CUDA device')
    parser.add_argument('--num_workers', type=int, default=4,
                        help='Number of data loading workers')

    args = parser.parse_args()

    # Setup
    setup_seed(args.seed)
    device = torch.device(f"cuda:{args.cuda}" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    print(f"\n{'='*60}")
    print(f"CHALLENGE 2: Generating Predictions")
    print(f"Model: {args.model_path}")
    print(f"Output: {args.output_file}")
    print(f"{'='*60}\n")

    # Parse releases and tasks
    releases = [r.strip() for r in args.releases.split(',')]
    tasks = [t.strip() for t in args.tasks.split(',')]

    # Load data
    print("Loading test data...")
    datasets = load_hbn_for_challenge2_multi_task(
        data_dir=Path(args.data_dir),
        releases=releases,
        tasks=tasks,
        mini=args.mini,
        seed=args.seed
    )

    # Use test set for predictions
    test_loader = DataLoader(
        datasets['test'],
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=args.num_workers
    )

    print(f"Test set: {len(datasets['test'])} samples")

    # Load model
    print("\nLoading model...")
    model = Challenge2Model(
        n_channels=129,
        n_times=200,
        sfreq=100,
        d_model=args.d_model,
        n_layer=args.n_layer,
        use_pretrained=False,
        dropout=args.dropout
    ).to(device)

    # Load weights
    model.load_state_dict(torch.load(args.model_path, map_location=device))
    print(f"Model loaded from {args.model_path}")

    # Generate predictions
    print("\nGenerating predictions...")
    predictions, targets, indices = generate_predictions(test_loader, model, device)

    # Calculate metrics
    rmse = np.sqrt(np.mean((predictions - targets) ** 2))
    target_std = np.std(targets)
    nrmse = rmse / target_std if target_std > 0 else float('inf')

    print(f"\nPrediction Statistics:")
    print(f"  RMSE: {rmse:.6f}")
    print(f"  NRMSE: {nrmse:.6f}")
    print(f"  Target std: {target_std:.6f}")
    print(f"  Predictions range: [{predictions.min():.3f}, {predictions.max():.3f}]")
    print(f"  Targets range: [{targets.min():.3f}, {targets.max():.3f}]")

    # Save predictions to CSV
    df = pd.DataFrame({
        'sample_index': indices,
        'prediction': predictions,
        'target': targets
    })

    df.to_csv(args.output_file, index=False)
    print(f"\n✅ Predictions saved to {args.output_file}")
    print(f"   Total samples: {len(df)}")


if __name__ == "__main__":
    main()
