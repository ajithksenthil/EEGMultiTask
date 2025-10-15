"""
Augmented Dataset Wrappers
Wraps existing datasets to apply augmentation on-the-fly during training.
"""

import torch
from torch.utils.data import Dataset
from augmentation.eeg_augmentations import EEGAugmentation, AugmentationConfig


class AugmentedDataset(Dataset):
    """
    Wrapper that applies augmentation to an existing dataset.
    Only augments during training, not during validation/testing.
    """

    def __init__(
        self,
        base_dataset: Dataset,
        augmentation: EEGAugmentation = None,
        apply_augmentation: bool = True
    ):
        """
        Args:
            base_dataset: Original dataset to wrap
            augmentation: EEGAugmentation instance (None = no augmentation)
            apply_augmentation: Whether to apply (False for val/test)
        """
        self.base_dataset = base_dataset
        self.augmentation = augmentation
        self.apply_augmentation = apply_augmentation

    def __len__(self):
        return len(self.base_dataset)

    def __getitem__(self, idx):
        # Get original sample
        sample = self.base_dataset[idx]

        # Handle different dataset formats
        if isinstance(sample, tuple):
            # Challenge 1 format: (X, y)
            if len(sample) == 2:
                X, y = sample

                # Apply augmentation if enabled
                if self.apply_augmentation and self.augmentation is not None:
                    X = self.augmentation(torch.from_numpy(X) if not isinstance(X, torch.Tensor) else X)

                return X, y

            # Challenge 2 format: (X, y, crop_inds, infos)
            elif len(sample) == 4:
                X, y, crop_inds, infos = sample

                # Apply augmentation if enabled
                if self.apply_augmentation and self.augmentation is not None:
                    X = self.augmentation(torch.from_numpy(X) if not isinstance(X, torch.Tensor) else X)

                return X, y, crop_inds, infos

        # Default: return as-is
        return sample

    def set_augmentation(self, apply: bool):
        """Enable/disable augmentation (e.g., turn off for validation)."""
        self.apply_augmentation = apply


def wrap_datasets_with_augmentation(
    datasets: dict,
    augmentation_config: str = 'none'
) -> dict:
    """
    Wrap train/val/test datasets with augmentation.

    Args:
        datasets: Dict with 'train', 'val', 'test' datasets
        augmentation_config: One of:
            - 'none': No augmentation
            - 'light': Light augmentation
            - 'medium': Medium augmentation
            - 'heavy': Heavy augmentation
            - 'recommended': Recommended config

    Returns:
        Dict with wrapped datasets
    """
    # Get augmentation config
    config_map = {
        'none': AugmentationConfig.no_augmentation(),
        'light': AugmentationConfig.light_augmentation(),
        'medium': AugmentationConfig.medium_augmentation(),
        'heavy': AugmentationConfig.heavy_augmentation(),
        'recommended': AugmentationConfig.recommended()
    }

    if augmentation_config not in config_map:
        raise ValueError(f"Unknown augmentation config: {augmentation_config}")

    aug = config_map[augmentation_config]

    # Wrap datasets
    return {
        'train': AugmentedDataset(
            datasets['train'],
            augmentation=aug,
            apply_augmentation=True  # Apply to training
        ),
        'val': AugmentedDataset(
            datasets['val'],
            augmentation=None,  # No augmentation for validation
            apply_augmentation=False
        ),
        'test': AugmentedDataset(
            datasets['test'],
            augmentation=None,  # No augmentation for testing
            apply_augmentation=False
        )
    }
