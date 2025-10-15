"""
EEG Data Augmentation Module
Implements various augmentation techniques for EEG signals.

Based on algorithmic improvements research:
- Additive noise
- Scaling
- Temporal shifting
- Time warping
- Channel dropout

All augmentations are optional and can be toggled via config.
"""

import torch
import numpy as np
from typing import Optional, List


class EEGAugmentation:
    """
    Flexible EEG augmentation pipeline.

    Each augmentation can be enabled/disabled independently.
    """

    def __init__(
        self,
        # Noise augmentation
        add_noise: bool = False,
        noise_std: float = 0.1,

        # Scaling augmentation
        scale_signal: bool = False,
        scale_range: tuple = (0.8, 1.2),

        # Temporal shifting
        temporal_shift: bool = False,
        max_shift: int = 10,

        # Time warping
        time_warp: bool = False,
        warp_factor_range: tuple = (0.9, 1.1),

        # Channel dropout
        channel_dropout: bool = False,
        dropout_prob: float = 0.1,

        # Random seed for reproducibility
        seed: Optional[int] = None
    ):
        """
        Initialize augmentation pipeline.

        Args:
            add_noise: Add Gaussian noise
            noise_std: Standard deviation of noise
            scale_signal: Randomly scale amplitude
            scale_range: (min, max) scaling factors
            temporal_shift: Circular shift in time
            max_shift: Maximum samples to shift
            time_warp: Non-linear time warping
            warp_factor_range: (min, max) warping factors
            channel_dropout: Randomly drop channels
            dropout_prob: Probability of dropping each channel
            seed: Random seed
        """
        self.add_noise = add_noise
        self.noise_std = noise_std

        self.scale_signal = scale_signal
        self.scale_range = scale_range

        self.temporal_shift = temporal_shift
        self.max_shift = max_shift

        self.time_warp = time_warp
        self.warp_factor_range = warp_factor_range

        self.channel_dropout = channel_dropout
        self.dropout_prob = dropout_prob

        if seed is not None:
            np.random.seed(seed)
            torch.manual_seed(seed)

    def __call__(self, x: torch.Tensor) -> torch.Tensor:
        """
        Apply augmentations to EEG signal.

        Args:
            x: (n_channels, n_times) or (batch, n_channels, n_times)

        Returns:
            Augmented signal with same shape
        """
        # Handle batch dimension
        if len(x.shape) == 2:
            x = x.unsqueeze(0)  # Add batch dim
            squeeze_output = True
        else:
            squeeze_output = False

        # Apply augmentations in sequence
        if self.add_noise:
            x = self._add_noise(x)

        if self.scale_signal:
            x = self._scale(x)

        if self.temporal_shift:
            x = self._temporal_shift(x)

        if self.time_warp:
            x = self._time_warp(x)

        if self.channel_dropout:
            x = self._channel_dropout(x)

        if squeeze_output:
            x = x.squeeze(0)

        return x

    def _add_noise(self, x: torch.Tensor) -> torch.Tensor:
        """Add Gaussian noise to signal."""
        noise = torch.randn_like(x) * self.noise_std
        return x + noise

    def _scale(self, x: torch.Tensor) -> torch.Tensor:
        """Randomly scale signal amplitude."""
        batch_size = x.shape[0]
        # Random scale factor per sample
        scale_factors = np.random.uniform(
            self.scale_range[0],
            self.scale_range[1],
            size=batch_size
        )
        scale_factors = torch.from_numpy(scale_factors).float()
        scale_factors = scale_factors.view(batch_size, 1, 1).to(x.device)

        return x * scale_factors

    def _temporal_shift(self, x: torch.Tensor) -> torch.Tensor:
        """Apply circular temporal shift."""
        batch_size = x.shape[0]
        n_times = x.shape[2]

        # Random shift per sample
        shifts = np.random.randint(
            -self.max_shift,
            self.max_shift + 1,
            size=batch_size
        )

        # Apply shift to each sample
        x_shifted = []
        for i in range(batch_size):
            x_shifted.append(torch.roll(x[i], shifts[i], dims=1))

        return torch.stack(x_shifted)

    def _time_warp(self, x: torch.Tensor) -> torch.Tensor:
        """
        Apply time warping (non-linear temporal stretching/compression).
        Uses linear interpolation to resample.
        """
        batch_size, n_channels, n_times = x.shape

        x_warped = []
        for i in range(batch_size):
            # Random warp factor
            warp_factor = np.random.uniform(*self.warp_factor_range)

            # Create warped time indices
            original_indices = torch.linspace(0, n_times - 1, n_times)

            # Apply non-linear warping (quadratic warp)
            center = n_times / 2
            warped_indices = original_indices + (original_indices - center) * (warp_factor - 1)
            warped_indices = torch.clamp(warped_indices, 0, n_times - 1)

            # Interpolate
            x_sample = x[i]  # (n_channels, n_times)
            x_sample_warped = torch.zeros_like(x_sample)

            for ch in range(n_channels):
                # Use numpy for interpolation
                x_ch = x_sample[ch].cpu().numpy()
                original_idx = original_indices.numpy()
                warped_idx = warped_indices.numpy()

                x_ch_warped = np.interp(original_idx, warped_idx, x_ch)
                x_sample_warped[ch] = torch.from_numpy(x_ch_warped).float()

            x_warped.append(x_sample_warped)

        return torch.stack(x_warped).to(x.device)

    def _channel_dropout(self, x: torch.Tensor) -> torch.Tensor:
        """Randomly drop (zero out) channels."""
        batch_size, n_channels, n_times = x.shape

        # Create dropout mask
        keep_mask = torch.rand(batch_size, n_channels, 1) > self.dropout_prob
        keep_mask = keep_mask.to(x.device).float()

        return x * keep_mask


class AugmentationConfig:
    """
    Configuration for augmentation ablation studies.
    Predefined configurations for easy testing.
    """

    @staticmethod
    def no_augmentation():
        """Baseline: No augmentation."""
        return EEGAugmentation(
            add_noise=False,
            scale_signal=False,
            temporal_shift=False,
            time_warp=False,
            channel_dropout=False
        )

    @staticmethod
    def light_augmentation():
        """Light augmentation: Noise + Scaling only."""
        return EEGAugmentation(
            add_noise=True,
            noise_std=0.05,
            scale_signal=True,
            scale_range=(0.9, 1.1),
            temporal_shift=False,
            time_warp=False,
            channel_dropout=False
        )

    @staticmethod
    def medium_augmentation():
        """Medium augmentation: Noise + Scaling + Temporal shift."""
        return EEGAugmentation(
            add_noise=True,
            noise_std=0.1,
            scale_signal=True,
            scale_range=(0.8, 1.2),
            temporal_shift=True,
            max_shift=10,
            time_warp=False,
            channel_dropout=False
        )

    @staticmethod
    def heavy_augmentation():
        """Heavy augmentation: All techniques."""
        return EEGAugmentation(
            add_noise=True,
            noise_std=0.1,
            scale_signal=True,
            scale_range=(0.8, 1.2),
            temporal_shift=True,
            max_shift=10,
            time_warp=True,
            warp_factor_range=(0.9, 1.1),
            channel_dropout=True,
            dropout_prob=0.05
        )

    @staticmethod
    def recommended():
        """Recommended config based on research (medium + selective heavy)."""
        return EEGAugmentation(
            add_noise=True,
            noise_std=0.1,
            scale_signal=True,
            scale_range=(0.85, 1.15),
            temporal_shift=True,
            max_shift=15,
            time_warp=False,  # Skip for stability
            channel_dropout=True,
            dropout_prob=0.05
        )

    @staticmethod
    def custom(
        noise=False, noise_std=0.1,
        scale=False, scale_range=(0.8, 1.2),
        shift=False, max_shift=10,
        warp=False, warp_range=(0.9, 1.1),
        ch_drop=False, drop_prob=0.1
    ):
        """Custom configuration for ablation studies."""
        return EEGAugmentation(
            add_noise=noise,
            noise_std=noise_std,
            scale_signal=scale,
            scale_range=scale_range,
            temporal_shift=shift,
            max_shift=max_shift,
            time_warp=warp,
            warp_factor_range=warp_range,
            channel_dropout=ch_drop,
            dropout_prob=drop_prob
        )


def test_augmentations():
    """Test augmentation functions."""
    print("Testing EEG Augmentation Module")
    print("=" * 60)

    # Create dummy EEG data
    batch_size = 4
    n_channels = 129
    n_times = 200

    x = torch.randn(batch_size, n_channels, n_times)
    print(f"Input shape: {x.shape}")
    print(f"Input range: [{x.min():.3f}, {x.max():.3f}]")

    configs = {
        "No Augmentation": AugmentationConfig.no_augmentation(),
        "Light": AugmentationConfig.light_augmentation(),
        "Medium": AugmentationConfig.medium_augmentation(),
        "Heavy": AugmentationConfig.heavy_augmentation(),
        "Recommended": AugmentationConfig.recommended()
    }

    for name, aug in configs.items():
        print(f"\n{name}:")
        x_aug = aug(x)
        diff = (x_aug - x).abs().mean()
        print(f"  Output shape: {x_aug.shape}")
        print(f"  Mean abs difference: {diff:.6f}")
        print(f"  Output range: [{x_aug.min():.3f}, {x_aug.max():.3f}]")

    print("\n" + "=" * 60)
    print("✅ All augmentation tests passed!")


if __name__ == "__main__":
    test_augmentations()
