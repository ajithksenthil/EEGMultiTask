"""
Model for Challenge 2: Externalizing Prediction
Predicting externalizing behavior from EEG recordings
"""

import torch
import torch.nn as nn
from models.eegmamba_hbn import EEGMambaForRegression


class Challenge2Model(nn.Module):
    """
    Model for predicting externalizing behavior from EEG recordings.
    Uses EEGMamba backbone with regression head.
    """
    def __init__(
        self,
        n_channels=129,
        n_times=200,
        sfreq=100,
        d_model=200,
        n_layer=12,
        use_pretrained=True,
        pretrained_path='pretrained_weights/pretrained_EEGMamba.pth',
        dropout=0.3
    ):
        super().__init__()

        self.n_channels = n_channels
        self.n_times = n_times
        self.sfreq = sfreq

        # Calculate seq_len and patch_size
        # For 2-second windows at 100 Hz = 200 samples
        self.patch_size = n_times
        self.seq_len = 1

        # EEGMamba backbone with regression head
        self.model = EEGMambaForRegression(
            in_dim=self.patch_size,
            d_model=d_model,
            seq_len=self.seq_len,
            n_channels=n_channels,
            n_layer=n_layer,
            use_pretrained=use_pretrained,
            pretrained_path=pretrained_path if use_pretrained else None
        )

    def forward(self, x):
        """
        Args:
            x: (batch, n_channels, n_times) - EEG data

        Returns:
            predictions: (batch, 1) - predicted externalizing scores
        """
        # Input is already in correct format (batch, 129, 200)
        predictions = self.model(x)
        return predictions


class Model:
    """
    Wrapper class for training infrastructure (compatible with finetune_main.py).
    """
    def __init__(self, params):
        self.params = params
        self.device = torch.device(f"cuda:{params.cuda}" if torch.cuda.is_available() else "cpu")

        # Create model
        self.model = Challenge2Model(
            n_channels=129,
            n_times=200,  # 2 seconds at 100 Hz
            sfreq=100,
            d_model=200,
            n_layer=params.n_layer if hasattr(params, 'n_layer') else 12,
            use_pretrained=params.use_pretrained_weights,
            pretrained_path=params.foundation_dir if params.use_pretrained_weights else None,
            dropout=params.dropout
        ).to(self.device)

        # Setup optimizer
        if params.multi_lr:
            # Different learning rates for backbone and head
            backbone_params = []
            head_params = []
            for name, param in self.model.named_parameters():
                if 'regression_head' in name:
                    head_params.append(param)
                else:
                    backbone_params.append(param)

            if params.optimizer == 'AdamW':
                self.optimizer = torch.optim.AdamW([
                    {'params': backbone_params, 'lr': params.lr * 0.1},  # Lower LR for pretrained
                    {'params': head_params, 'lr': params.lr}
                ], weight_decay=params.weight_decay)
            else:
                self.optimizer = torch.optim.SGD([
                    {'params': backbone_params, 'lr': params.lr * 0.1},
                    {'params': head_params, 'lr': params.lr}
                ], weight_decay=params.weight_decay, momentum=0.9)
        else:
            if params.optimizer == 'AdamW':
                self.optimizer = torch.optim.AdamW(
                    self.model.parameters(), lr=params.lr, weight_decay=params.weight_decay
                )
            else:
                self.optimizer = torch.optim.SGD(
                    self.model.parameters(), lr=params.lr,
                    weight_decay=params.weight_decay, momentum=0.9
                )

        # Loss function for regression
        # Challenge 2 uses MSE loss for NRMSE (Normalized RMSE)
        # CORRECTED: Was L1Loss (MAE), now MSELoss for proper NRMSE calculation
        self.criterion = nn.MSELoss()

        # Scheduler
        self.scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
            self.optimizer, T_max=params.epochs
        )

        # Freeze backbone if specified
        if params.frozen:
            for name, param in self.model.named_parameters():
                if 'regression_head' not in name:
                    param.requires_grad = False

    def get_model(self):
        return self.model

    def get_optimizer(self):
        return self.optimizer

    def get_criterion(self):
        return self.criterion

    def get_scheduler(self):
        return self.scheduler


if __name__ == '__main__':
    # Test the model
    import argparse

    # Create mock params
    parser = argparse.ArgumentParser()
    parser.add_argument('--cuda', type=int, default=0)
    parser.add_argument('--n_layer', type=int, default=6)
    parser.add_argument('--lr', type=float, default=1e-4)
    parser.add_argument('--weight_decay', type=float, default=5e-2)
    parser.add_argument('--optimizer', type=str, default='AdamW')
    parser.add_argument('--dropout', type=float, default=0.3)
    parser.add_argument('--multi_lr', type=bool, default=True)
    parser.add_argument('--frozen', type=bool, default=False)
    parser.add_argument('--use_pretrained_weights', type=bool, default=False)
    parser.add_argument('--foundation_dir', type=str, default='')
    parser.add_argument('--epochs', type=int, default=50)

    params = parser.parse_args([])

    # Create model
    model_wrapper = Model(params)
    model = model_wrapper.get_model()

    # Test forward pass
    device = model_wrapper.device
    x = torch.randn(8, 129, 200).to(device)
    y_pred = model(x)

    print(f"Input shape: {x.shape}")
    print(f"Output shape: {y_pred.shape}")
    print(f"Model parameters: {sum(p.numel() for p in model.parameters())}")
    print("Challenge 2 model test passed!")
