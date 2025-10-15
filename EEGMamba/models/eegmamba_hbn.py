import torch
import torch.nn as nn
import torch.nn.functional as F
from modules.config_mamba import MambaConfig
from modules.mixer_seq_simple import MixerModel
from einops import rearrange

class EEGMambaHBN(nn.Module):
    """
    EEGMamba adapted for HBN-EEG dataset with 129 channels.
    Modified for regression tasks (Challenge 1 & 2).
    """
    def __init__(self, in_dim=200, out_dim=200, d_model=200, dim_feedforward=800,
                 seq_len=30, n_layer=12, nhead=8, n_channels=129):
        super().__init__()
        self.n_channels = n_channels
        self.seq_len = seq_len
        self.in_dim = in_dim

        # Modified patch embedding to handle 129 channels
        self.patch_embedding = PatchEmbeddingHBN(in_dim, out_dim, d_model, seq_len, n_channels)

        # Mamba encoder configuration
        config = MambaConfig()
        config.ssm_cfg = {
            "layer": "Mamba2",
            "headdim": 50,
            "d_state": 64,
        }
        self.encoder = MixerModel(
            d_model=config.d_model,
            n_layer=config.n_layer,
            d_intermediate=config.d_intermediate,
            ssm_cfg=config.ssm_cfg,
            attn_layer_idx=config.attn_layer_idx,
            attn_cfg=config.attn_cfg,
            rms_norm=config.rms_norm,
            initializer_cfg=None,
            fused_add_norm=config.fused_add_norm,
            residual_in_fp32=config.residual_in_fp32,
        )

        # Project out
        self.proj_out = nn.Sequential(
            nn.Linear(d_model, out_dim),
        )

        self.apply(_weights_init)

    def forward(self, x, mask=None):
        """
        Args:
            x: (batch, n_channels, n_timepoints) or (batch, n_channels, seq_len, patch_size)
        Returns:
            out: (batch, n_channels, seq_len, out_dim)
        """
        # Handle both input formats
        if len(x.shape) == 3:
            # Input is (batch, n_channels, n_timepoints)
            # Need to reshape to (batch, n_channels, seq_len, patch_size)
            bz, ch_num, total_time = x.shape
            patch_size = self.in_dim
            seq_len = total_time // patch_size

            # Truncate if necessary
            if total_time % patch_size != 0:
                x = x[:, :, :seq_len * patch_size]

            x = x.reshape(bz, ch_num, seq_len, patch_size)

        bz, ch_num, seq_len, patch_size = x.shape

        # Patch embedding
        hidden_states = self.patch_embedding(x, mask=mask)

        # Flatten for encoder: (batch, n_channels * seq_len, d_model)
        hidden_states = rearrange(hidden_states, 'b c l d -> b (c l) d')

        # Mamba encoder
        hidden_states = self.encoder(hidden_states)

        # Reshape back: (batch, n_channels, seq_len, d_model)
        hidden_states = rearrange(hidden_states, 'b (c l) d -> b c l d', l=seq_len)

        # Project out
        out = self.proj_out(hidden_states)

        return out


class PatchEmbeddingHBN(nn.Module):
    """
    Modified patch embedding for HBN dataset with 129 channels.
    """
    def __init__(self, in_dim, out_dim, d_model, seq_len, n_channels=129):
        super().__init__()
        self.d_model = d_model
        self.n_channels = n_channels

        # Positional encoding with depthwise convolution
        self.positional_encoding = nn.Sequential(
            nn.Conv2d(in_channels=d_model, out_channels=d_model, kernel_size=(7, 7),
                     stride=(1, 1), padding=(3, 3), groups=d_model, bias=False),
        )

        # Mask encoding parameter
        self.mask_encoding = nn.Parameter(torch.zeros(in_dim), requires_grad=False)

        # Time embedding - modified to handle variable channel counts
        self.proj_in = nn.Sequential(
            nn.Conv2d(in_channels=1, out_channels=25, kernel_size=(1, 49),
                     stride=(1, 25), padding=(0, 24), bias=False),
            nn.GroupNorm(5, 25),
            nn.GELU(),
        )

        # Spectral projection
        self.spectral_proj = nn.Sequential(
            nn.Linear(101, d_model, bias=False),
            nn.Dropout(0.1),
        )

    def forward(self, x, mask=None):
        """
        Args:
            x: (batch, n_channels, patch_num, patch_size)
        Returns:
            patch_emb: (batch, n_channels, patch_num, d_model)
        """
        bz, ch_num, patch_num, patch_size = x.shape

        # Apply mask if provided
        if mask is None:
            mask_x = x
        else:
            mask_x = x.clone()
            mask_x[mask == 1] = self.mask_encoding

        # Rearrange for processing
        mask_x = rearrange(mask_x, 'b c l d -> b d c l')

        # Time embedding
        time_x = rearrange(mask_x, 'b d c l -> b (c l) d').unsqueeze(1)
        time_emb = self.proj_in(time_x)
        time_emb = time_emb.permute(0, 2, 1, 3).contiguous().view(bz, ch_num, patch_num, self.d_model)

        # Frequency embedding using FFT
        freq_x = rearrange(mask_x, 'b d c l -> b c l d')
        spectral = torch.fft.rfft(freq_x, dim=-1, norm='forward')
        spectral = torch.abs(spectral)
        spectral_emb = self.spectral_proj(spectral)

        # Combine time and spectral embeddings
        patch_emb = time_emb + spectral_emb

        # Add positional encoding
        positional_embedding = self.positional_encoding(patch_emb.permute(0, 3, 1, 2))
        positional_embedding = positional_embedding.permute(0, 2, 3, 1)

        patch_emb = patch_emb + positional_embedding

        return patch_emb


class EEGMambaForRegression(nn.Module):
    """
    Wrapper for EEGMamba that adds a regression head for Challenge 1 & 2.
    """
    def __init__(self, in_dim=200, d_model=200, seq_len=1, n_channels=129,
                 n_layer=12, use_pretrained=False, pretrained_path=None):
        super().__init__()

        # Base EEGMamba model
        self.backbone = EEGMambaHBN(
            in_dim=in_dim,
            out_dim=d_model,
            d_model=d_model,
            seq_len=seq_len,
            n_layer=n_layer,
            n_channels=n_channels
        )

        # Load pretrained weights if specified
        if use_pretrained and pretrained_path:
            self._load_pretrained(pretrained_path)

        # Regression head
        # Input: (batch, n_channels, seq_len, d_model)
        # Output: (batch, 1)
        self.regression_head = nn.Sequential(
            nn.Linear(d_model, 128),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(128, 1)
        )

    def _load_pretrained(self, pretrained_path):
        """Load pretrained weights with flexible loading."""
        try:
            state_dict = torch.load(pretrained_path, map_location='cpu')
            # Try to load matching weights
            model_dict = self.backbone.state_dict()
            pretrained_dict = {k: v for k, v in state_dict.items() if k in model_dict and v.shape == model_dict[k].shape}
            model_dict.update(pretrained_dict)
            self.backbone.load_state_dict(model_dict, strict=False)
            print(f"Loaded {len(pretrained_dict)}/{len(state_dict)} pretrained weights")
        except Exception as e:
            print(f"Could not load pretrained weights: {e}")

    def forward(self, x):
        """
        Args:
            x: (batch, n_channels, n_timepoints)
        Returns:
            out: (batch, 1) - regression output
        """
        # Get backbone features
        features = self.backbone(x)  # (batch, n_channels, seq_len, d_model)

        # Global average pooling over channels and time
        # (batch, n_channels, seq_len, d_model) -> (batch, d_model)
        features = features.mean(dim=[1, 2])

        # Apply regression head
        out = self.regression_head(features)

        return out


def _weights_init(m):
    if isinstance(m, nn.Linear):
        nn.init.kaiming_normal_(m.weight, mode='fan_out', nonlinearity='relu')
    if isinstance(m, nn.Conv1d) or isinstance(m, nn.Conv2d):
        nn.init.kaiming_normal_(m.weight, mode='fan_out', nonlinearity='relu')
    elif isinstance(m, nn.BatchNorm1d) or isinstance(m, nn.BatchNorm2d):
        nn.init.constant_(m.weight, 1)
        nn.init.constant_(m.bias, 0)


if __name__ == '__main__':
    # Test the model
    device = 'cuda' if torch.cuda.is_available() else 'cpu'

    # Test with HBN input format: (batch, 129 channels, 200 timepoints)
    model = EEGMambaForRegression(
        in_dim=200,
        d_model=200,
        seq_len=1,
        n_channels=129,
        n_layer=6  # Smaller for testing
    ).to(device)

    # Create mock input
    mock_input = torch.randn(4, 129, 200).to(device)

    # Forward pass
    output = model(mock_input)
    print(f"Input shape: {mock_input.shape}")
    print(f"Output shape: {output.shape}")
    print(f"Model has {sum(p.numel() for p in model.parameters())} parameters")
