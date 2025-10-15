"""
Simplified EEGMamba for HBN dataset - uses Transformer instead of Mamba
This version works without mamba_ssm dependency (which isn't available on competition platform)
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from einops import rearrange

class SimpleEEGModel(nn.Module):
    """
    Simplified EEG model using Transformers instead of Mamba.
    Works with competition infrastructure (no mamba_ssm required).
    """
    def __init__(self, in_dim=200, out_dim=200, d_model=200, dim_feedforward=800,
                 seq_len=1, n_layer=6, nhead=8, n_channels=129):
        super().__init__()
        self.n_channels = n_channels
        self.seq_len = seq_len
        self.in_dim = in_dim
        self.d_model = d_model

        # Patch embedding
        self.patch_embedding = SimplePatchEmbedding(in_dim, d_model, n_channels)

        # Transformer encoder (instead of Mamba)
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_model,
            nhead=nhead,
            dim_feedforward=dim_feedforward,
            batch_first=True,
            norm_first=True,
            activation=F.gelu,
            dropout=0.1
        )
        self.encoder = nn.TransformerEncoder(encoder_layer, num_layers=n_layer)

        # Project out
        self.proj_out = nn.Sequential(
            nn.Linear(d_model, out_dim),
        )

        self.apply(_weights_init)

    def forward(self, x, mask=None):
        """
        Args:
            x: (batch, n_channels, n_timepoints)
        Returns:
            out: (batch, n_channels, seq_len, out_dim)
        """
        # Handle input reshaping
        if len(x.shape) == 3:
            bz, ch_num, total_time = x.shape
            patch_size = self.in_dim
            seq_len = total_time // patch_size

            if total_time % patch_size != 0:
                x = x[:, :, :seq_len * patch_size]

            x = x.reshape(bz, ch_num, seq_len, patch_size)

        bz, ch_num, seq_len, patch_size = x.shape

        # Patch embedding
        hidden_states = self.patch_embedding(x)  # (batch, n_channels, seq_len, d_model)

        # Flatten for encoder
        hidden_states = rearrange(hidden_states, 'b c l d -> b (c l) d')

        # Transformer encoder
        hidden_states = self.encoder(hidden_states)

        # Reshape back
        hidden_states = rearrange(hidden_states, 'b (c l) d -> b c l d', l=seq_len)

        # Project out
        out = self.proj_out(hidden_states)

        return out


class SimplePatchEmbedding(nn.Module):
    """Simplified patch embedding without Mamba dependencies."""
    def __init__(self, in_dim, d_model, n_channels=129):
        super().__init__()
        self.d_model = d_model
        self.n_channels = n_channels

        # Time embedding
        self.proj_in = nn.Sequential(
            nn.Conv1d(n_channels, d_model // 2, kernel_size=49, stride=25, padding=24),
            nn.GroupNorm(4, d_model // 2),
            nn.GELU(),
        )

        # Spectral projection
        self.spectral_proj = nn.Sequential(
            nn.Linear(101, d_model // 2, bias=False),
            nn.Dropout(0.1),
        )

        # Positional encoding
        self.positional_encoding = nn.Parameter(torch.randn(1, n_channels, 1, d_model))

    def forward(self, x):
        """
        Args:
            x: (batch, n_channels, patch_num, patch_size)
        Returns:
            patch_emb: (batch, n_channels, patch_num, d_model)
        """
        bz, ch_num, patch_num, patch_size = x.shape

        # Time embedding
        time_x = rearrange(x, 'b c l d -> b c (l d)')
        time_emb = self.proj_in(time_x)  # (batch, d_model//2, reduced_seq)
        # Interpolate to match patch_num
        if time_emb.size(2) != patch_num:
            time_emb = F.interpolate(time_emb, size=patch_num, mode='linear', align_corners=False)
        time_emb = time_emb.permute(0, 2, 1).unsqueeze(1).expand(-1, ch_num, -1, -1)  # (batch, ch, patch_num, d//2)

        # Frequency embedding
        spectral = torch.fft.rfft(x, dim=-1, norm='forward')
        spectral = torch.abs(spectral)
        spectral_emb = self.spectral_proj(spectral)  # (batch, ch, patch_num, d//2)

        # Combine embeddings
        patch_emb = torch.cat([time_emb, spectral_emb], dim=-1)

        # Add positional encoding
        if self.positional_encoding.size(2) != patch_num:
            pos_enc = F.interpolate(self.positional_encoding.squeeze(0), size=patch_num, mode='linear', align_corners=False).unsqueeze(0)
        else:
            pos_enc = self.positional_encoding
        patch_emb = patch_emb + pos_enc

        return patch_emb


class SimpleEEGForRegression(nn.Module):
    """Simple EEG model for regression tasks."""
    def __init__(self, in_dim=200, d_model=200, seq_len=1, n_channels=129,
                 n_layer=6, nhead=8):
        super().__init__()

        # Base model
        self.backbone = SimpleEEGModel(
            in_dim=in_dim,
            out_dim=d_model,
            d_model=d_model,
            seq_len=seq_len,
            n_layer=n_layer,
            nhead=nhead,
            n_channels=n_channels
        )

        # Regression head - simple MLP after pooling
        self.regression_head = nn.Sequential(
            nn.Linear(d_model, 256),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(256, 64),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(64, 1)
        )

    def forward(self, x):
        """
        Args:
            x: (batch, n_channels, n_timepoints)
        Returns:
            out: (batch, 1)
        """
        features = self.backbone(x)  # (batch, n_channels, seq_len, d_model)

        # Global average pooling over channels and sequence
        features = features.mean(dim=[1, 2])  # (batch, d_model)

        # Regression head
        out = self.regression_head(features)
        return out


def _weights_init(m):
    if isinstance(m, nn.Linear):
        nn.init.kaiming_normal_(m.weight, mode='fan_out', nonlinearity='relu')
    if isinstance(m, nn.Conv1d) or isinstance(m, nn.Conv2d):
        nn.init.kaiming_normal_(m.weight, mode='fan_out', nonlinearity='relu')
    elif isinstance(m, (nn.BatchNorm1d, nn.BatchNorm2d, nn.GroupNorm)):
        nn.init.constant_(m.weight, 1)
        nn.init.constant_(m.bias, 0)


if __name__ == '__main__':
    # Test the model
    device = 'cuda' if torch.cuda.is_available() else 'cpu'

    model = SimpleEEGForRegression(
        in_dim=200,
        d_model=200,
        seq_len=1,
        n_channels=129,
        n_layer=4,
        nhead=8
    ).to(device)

    # Test input
    x = torch.randn(4, 129, 200).to(device)
    y = model(x)

    print(f"Input shape: {x.shape}")
    print(f"Output shape: {y.shape}")
    print(f"Parameters: {sum(p.numel() for p in model.parameters())}")
    print("✓ Model test passed!")
