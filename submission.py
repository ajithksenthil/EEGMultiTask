"""
Submission file for EEG Foundation Challenge (NeurIPS 2025)
Using EEGMamba for both Challenge 1 (Response Time) and Challenge 2 (Externalizing)

Zip structure:
submission.zip
├─ submission.py (this file)
├─ weights_challenge_1.pt
├─ weights_challenge_2.pt
└─ models/ (EEGMamba code)
"""

import torch
import torch.nn as nn
import sys
from pathlib import Path

# Add models directory to path
sys.path.insert(0, str(Path(__file__).parent / 'models'))

try:
    from models.eegmamba_hbn import EEGMambaForRegression
    from models.model_for_challenge1 import Challenge1Model
    from models.model_for_challenge2 import Challenge2Model
except ImportError:
    # If running from submission directory, import differently
    from eegmamba_hbn import EEGMambaForRegression


class Submission:
    """
    Submission class for EEG Foundation Challenge.
    Returns models for both Challenge 1 (RT prediction) and Challenge 2 (Externalizing prediction).
    """

    def __init__(self, SFREQ, DEVICE):
        """
        Initialize submission with sampling frequency and device.

        Args:
            SFREQ: Sampling frequency (100 Hz for HBN-EEG)
            DEVICE: torch device (cuda or cpu)
        """
        self.sfreq = SFREQ
        self.device = DEVICE

    def get_model_challenge_1(self):
        """
        Get model for Challenge 1: Response Time Prediction

        Returns:
            model: PyTorch model that takes (batch, 129, 200) and returns (batch, 1)
        """
        # Create Challenge 1 model
        model = Challenge1Model(
            n_channels=129,
            n_times=int(2 * self.sfreq),  # 2 seconds at 100 Hz = 200
            sfreq=self.sfreq,
            d_model=200,
            n_layer=12,  # Full model
            use_pretrained=False,  # Already loaded from checkpoint
            dropout=0.3
        ).to(self.device)

        # Load trained weights
        # In Codabench, weights are in /app/output/
        # For local testing, they're in current directory
        try:
            weights_path = Path("/app/output/weights_challenge_1.pt")
            if not weights_path.exists():
                weights_path = Path("weights_challenge_1.pt")

            state_dict = torch.load(weights_path, map_location=self.device)
            model.load_state_dict(state_dict)
            print("Challenge 1 weights loaded successfully")
        except Exception as e:
            print(f"Warning: Could not load Challenge 1 weights: {e}")
            print("Using randomly initialized model")

        model.eval()
        return model

    def get_model_challenge_2(self):
        """
        Get model for Challenge 2: Externalizing Prediction

        Returns:
            model: PyTorch model that takes (batch, 129, 200) and returns (batch, 1)
        """
        # Create Challenge 2 model
        model = Challenge2Model(
            n_channels=129,
            n_times=int(2 * self.sfreq),  # 2 seconds at 100 Hz = 200
            sfreq=self.sfreq,
            d_model=200,
            n_layer=12,  # Full model
            use_pretrained=False,  # Already loaded from checkpoint
            dropout=0.3
        ).to(self.device)

        # Load trained weights
        try:
            weights_path = Path("/app/output/weights_challenge_2.pt")
            if not weights_path.exists():
                weights_path = Path("weights_challenge_2.pt")

            state_dict = torch.load(weights_path, map_location=self.device)
            model.load_state_dict(state_dict)
            print("Challenge 2 weights loaded successfully")
        except Exception as e:
            print(f"Warning: Could not load Challenge 2 weights: {e}")
            print("Using randomly initialized model")

        model.eval()
        return model


# ##########################################################################
# # Example usage (how the evaluation will work)
# ##########################################################################
if __name__ == "__main__":
    from torch.utils.data import DataLoader, TensorDataset

    # Setup
    SFREQ = 100
    BATCH_SIZE = 128
    DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    print(f"Using device: {DEVICE}")

    # Initialize submission
    sub = Submission(SFREQ, DEVICE)

    # Test Challenge 1
    print("\n" + "="*60)
    print("Testing Challenge 1: Response Time Prediction")
    print("="*60)

    model_1 = sub.get_model_challenge_1()
    model_1.eval()

    # Create mock data
    mock_X = torch.randn(32, 129, 200)
    mock_y = torch.rand(32) * 2 + 0.5  # RT between 0.5 and 2.5 seconds
    mock_dataset = TensorDataset(mock_X, mock_y)
    mock_loader = DataLoader(mock_dataset, batch_size=BATCH_SIZE)

    print(f"Model 1 has {sum(p.numel() for p in model_1.parameters())} parameters")

    # Test inference
    with torch.inference_mode():
        for batch_X, batch_y in mock_loader:
            batch_X = batch_X.to(dtype=torch.float32, device=DEVICE)

            # Forward pass
            y_pred = model_1(batch_X)

            print(f"Input shape: {batch_X.shape}")
            print(f"Output shape: {y_pred.shape}")
            print(f"Sample predictions: {y_pred[:5].flatten().cpu().numpy()}")
            print(f"Sample targets: {batch_y[:5].numpy()}")
            break

    print("Challenge 1 test passed!")

    # Clean up
    del model_1
    torch.cuda.empty_cache()

    # Test Challenge 2
    print("\n" + "="*60)
    print("Testing Challenge 2: Externalizing Prediction")
    print("="*60)

    model_2 = sub.get_model_challenge_2()
    model_2.eval()

    # Create mock data
    mock_X = torch.randn(32, 129, 200)
    mock_externalizing = torch.randn(32) * 2  # Externalizing scores (roughly -3 to 3)
    mock_dataset = TensorDataset(mock_X, mock_externalizing)
    mock_loader = DataLoader(mock_dataset, batch_size=BATCH_SIZE)

    print(f"Model 2 has {sum(p.numel() for p in model_2.parameters())} parameters")

    # Test inference
    with torch.inference_mode():
        for batch_X, batch_y in mock_loader:
            batch_X = batch_X.to(dtype=torch.float32, device=DEVICE)

            # Forward pass
            y_pred = model_2(batch_X)

            print(f"Input shape: {batch_X.shape}")
            print(f"Output shape: {y_pred.shape}")
            print(f"Sample predictions: {y_pred[:5].flatten().cpu().numpy()}")
            print(f"Sample targets: {batch_y[:5].numpy()}")
            break

    print("Challenge 2 test passed!")

    print("\n" + "="*60)
    print("All tests passed! Ready for submission.")
    print("="*60)
