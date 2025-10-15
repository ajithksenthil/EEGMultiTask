"""
Preprocessing pipeline for HBN-EEG dataset to work with EEGMamba.
Uses eegdash for compatibility with competition format.
"""

import numpy as np
import torch
from pathlib import Path
from eegdash.dataset import EEGChallengeDataset
from braindecode.preprocessing import preprocess, Preprocessor, create_windows_from_events
from braindecode.datasets import BaseConcatDataset
from sklearn.model_selection import train_test_split
from sklearn.utils import check_random_state
import pandas as pd


def load_hbn_for_challenge1(
    data_dir,
    release="R5",
    mini=True,
    epoch_len_s=2.0,
    sfreq=100,
    val_frac=0.1,
    test_frac=0.1,
    seed=2025
):
    """
    Load HBN dataset for Challenge 1 (Response Time prediction).

    Args:
        data_dir: Path to data directory
        release: Release number (e.g., "R5")
        mini: Whether to use mini version
        epoch_len_s: Epoch length in seconds
        sfreq: Sampling frequency
        val_frac: Validation fraction
        test_frac: Test fraction
        seed: Random seed

    Returns:
        Dictionary with train/val/test dataloaders
    """
    from eegdash.hbn.windows import (
        annotate_trials_with_target,
        add_aux_anchors,
        add_extras_columns,
        keep_only_recordings_with,
    )

    # Load dataset
    dataset_ccd = EEGChallengeDataset(
        task="contrastChangeDetection",
        release=release,
        cache_dir=data_dir,
        mini=mini
    )

    # Preprocessing transformations
    transformation_offline = [
        Preprocessor(
            annotate_trials_with_target,
            target_field="rt_from_stimulus",
            epoch_length=epoch_len_s,
            require_stimulus=True,
            require_response=True,
            apply_on_array=False,
        ),
        Preprocessor(add_aux_anchors, apply_on_array=False),
    ]
    preprocess(dataset_ccd, transformation_offline, n_jobs=1)

    # Create windows
    ANCHOR = "stimulus_anchor"
    SHIFT_AFTER_STIM = 0.5
    WINDOW_LEN = 2.0

    dataset = keep_only_recordings_with(ANCHOR, dataset_ccd)

    single_windows = create_windows_from_events(
        dataset,
        mapping={ANCHOR: 0},
        trial_start_offset_samples=int(SHIFT_AFTER_STIM * sfreq),
        trial_stop_offset_samples=int((SHIFT_AFTER_STIM + WINDOW_LEN) * sfreq),
        window_size_samples=int(epoch_len_s * sfreq),
        window_stride_samples=sfreq,
        preload=True,
    )

    # Add metadata
    single_windows = add_extras_columns(
        single_windows,
        dataset,
        desc=ANCHOR,
        keys=("target", "rt_from_stimulus", "rt_from_trialstart",
              "stimulus_onset", "response_onset", "correct", "response_type")
    )

    # Split by subjects
    meta_information = single_windows.get_metadata()
    subjects = meta_information["subject"].unique()

    # Remove subjects with issues (from competition starter kit)
    sub_rm = ["NDARWV769JM7", "NDARME789TD2", "NDARUA442ZVF", "NDARJP304NK1",
              "NDARTY128YLU", "NDARDW550GU6", "NDARLD243KRE", "NDARUJ292JXV", "NDARBA381JGH"]
    subjects = [s for s in subjects if s not in sub_rm]

    # Split subjects
    train_subj, valid_test_subject = train_test_split(
        subjects, test_size=(val_frac + test_frac),
        random_state=check_random_state(seed), shuffle=True
    )

    valid_subj, test_subj = train_test_split(
        valid_test_subject, test_size=test_frac,
        random_state=check_random_state(seed + 1), shuffle=True
    )

    # Create splits
    subject_split = single_windows.split("subject")
    train_set, valid_set, test_set = [], [], []

    for s in subject_split:
        if s in train_subj:
            train_set.append(subject_split[s])
        elif s in valid_subj:
            valid_set.append(subject_split[s])
        elif s in test_subj:
            test_set.append(subject_split[s])

    train_set = BaseConcatDataset(train_set)
    valid_set = BaseConcatDataset(valid_set)
    test_set = BaseConcatDataset(test_set)

    print(f"Challenge 1 - Train: {len(train_set)}, Val: {len(valid_set)}, Test: {len(test_set)}")

    return {
        'train': train_set,
        'val': valid_set,
        'test': test_set
    }


def load_hbn_for_challenge1_multi_release(
    data_dir,
    releases=None,
    mini=True,
    epoch_len_s=2.0,
    sfreq=100,
    val_frac=0.15,
    test_frac=0.15,
    seed=2025
):
    """
    Load HBN dataset for Challenge 1 from MULTIPLE releases.
    Combines all CCD recordings across specified releases.

    Args:
        data_dir: Path to data directory
        releases: List of release names (e.g., ["R1", "R2", "R5"]). If None, uses all R1-R11
        mini: Whether to use mini version
        epoch_len_s: Epoch length in seconds
        sfreq: Sampling frequency
        val_frac: Validation fraction
        test_frac: Test fraction
        seed: Random seed

    Returns:
        Dictionary with train/val/test datasets
    """
    from eegdash.hbn.windows import (
        annotate_trials_with_target,
        add_aux_anchors,
        add_extras_columns,
        keep_only_recordings_with,
    )

    # Default to all releases if not specified
    if releases is None:
        releases = [f"R{i}" for i in range(1, 12)]

    print(f"Loading Challenge 1 CCD data from {len(releases)} releases...")

    # Load all datasets
    all_datasets_list = []
    for release in releases:
        try:
            dataset_ccd = EEGChallengeDataset(
                task="contrastChangeDetection",
                release=release,
                cache_dir=data_dir / f"{release}_mini" if mini else data_dir / release,
                mini=mini
            )

            if len(dataset_ccd.datasets) > 0:
                all_datasets_list.append(dataset_ccd)
                print(f"  ✅ {release}: {len(dataset_ccd.datasets)} recordings")
            else:
                print(f"  ⚠️ {release}: No recordings found")
        except Exception as e:
            print(f"  ❌ {release}: Error - {str(e)}")
            continue

    if len(all_datasets_list) == 0:
        raise ValueError("No datasets loaded! Check releases and data directory.")

    # Combine all datasets
    combined_dataset = BaseConcatDataset(all_datasets_list)
    print(f"\nTotal recordings loaded: {len(combined_dataset.datasets)}")

    # Preprocessing transformations
    transformation_offline = [
        Preprocessor(
            annotate_trials_with_target,
            target_field="rt_from_stimulus",
            epoch_length=epoch_len_s,
            require_stimulus=True,
            require_response=True,
            apply_on_array=False,
        ),
        Preprocessor(add_aux_anchors, apply_on_array=False),
    ]
    preprocess(combined_dataset, transformation_offline, n_jobs=1)

    # Create windows
    ANCHOR = "stimulus_anchor"
    SHIFT_AFTER_STIM = 0.5
    WINDOW_LEN = 2.0

    dataset = keep_only_recordings_with(ANCHOR, combined_dataset)

    single_windows = create_windows_from_events(
        dataset,
        mapping={ANCHOR: 0},
        trial_start_offset_samples=int(SHIFT_AFTER_STIM * sfreq),
        trial_stop_offset_samples=int((SHIFT_AFTER_STIM + WINDOW_LEN) * sfreq),
        window_size_samples=int(epoch_len_s * sfreq),
        window_stride_samples=sfreq,
        preload=True,
    )

    # Add metadata
    single_windows = add_extras_columns(
        single_windows,
        dataset,
        desc=ANCHOR,
        keys=("target", "rt_from_stimulus", "rt_from_trialstart",
              "stimulus_onset", "response_onset", "correct", "response_type")
    )

    # Split by subjects
    meta_information = single_windows.get_metadata()
    subjects = meta_information["subject"].unique()

    # Remove subjects with issues
    sub_rm = ["NDARWV769JM7", "NDARME789TD2", "NDARUA442ZVF", "NDARJP304NK1",
              "NDARTY128YLU", "NDARDW550GU6", "NDARLD243KRE", "NDARUJ292JXV", "NDARBA381JGH"]
    subjects = [s for s in subjects if s not in sub_rm]

    print(f"Total subjects after filtering: {len(subjects)}")

    # Split subjects
    train_subj, valid_test_subject = train_test_split(
        subjects, test_size=(val_frac + test_frac),
        random_state=check_random_state(seed), shuffle=True
    )

    valid_subj, test_subj = train_test_split(
        valid_test_subject, test_size=test_frac / (val_frac + test_frac),
        random_state=check_random_state(seed + 1), shuffle=True
    )

    # Create splits
    subject_split = single_windows.split("subject")
    train_set, valid_set, test_set = [], [], []

    for s in subject_split:
        if s in train_subj:
            train_set.append(subject_split[s])
        elif s in valid_subj:
            valid_set.append(subject_split[s])
        elif s in test_subj:
            test_set.append(subject_split[s])

    train_set = BaseConcatDataset(train_set)
    valid_set = BaseConcatDataset(valid_set)
    test_set = BaseConcatDataset(test_set)

    print(f"\nChallenge 1 (Multi-Release) - Train: {len(train_set)}, Val: {len(valid_set)}, Test: {len(test_set)}")
    print(f"Train subjects: {len(train_subj)}, Val subjects: {len(valid_subj)}, Test subjects: {len(test_subj)}")

    return {
        'train': train_set,
        'val': valid_set,
        'test': test_set
    }


def load_hbn_for_challenge2_multi_task(
    data_dir,
    releases=None,
    tasks=None,
    mini=True,
    sfreq=100,
    window_size_s=4.0,
    window_stride_s=2.0,
    val_frac=0.15,
    test_frac=0.15,
    seed=2025
):
    """
    Load HBN dataset for Challenge 2 from MULTIPLE releases and tasks.
    Combines all specified task recordings across releases.

    Args:
        data_dir: Path to data directory
        releases: List of release names (e.g., ["R1", "R2"]). If None, uses all R1-R11
        tasks: List of task names. If None, uses only tasks available in mini: ["contrastChangeDetection", "symbolSearch"]
        mini: Whether to use mini version
        sfreq: Sampling frequency
        window_size_s: Window size in seconds
        window_stride_s: Window stride in seconds
        val_frac: Validation fraction
        test_frac: Test fraction
        seed: Random seed

    Returns:
        Dictionary with train/val/test datasets
    """
    from braindecode.preprocessing import create_fixed_length_windows
    import math

    # Default to all releases if not specified
    if releases is None:
        releases = [f"R{i}" for i in range(1, 12)]

    # Default to only available tasks in mini releases
    if tasks is None:
        tasks = ["contrastChangeDetection", "symbolSearch"]

    print(f"Loading Challenge 2 data from {len(releases)} releases, {len(tasks)} tasks...")

    # Remove problematic subjects
    sub_rm = ["NDARWV769JM7", "NDARME789TD2", "NDARUA442ZVF", "NDARJP304NK1",
              "NDARTY128YLU", "NDARDW550GU6", "NDARLD243KRE", "NDARUJ292JXV", "NDARBA381JGH"]

    # Load datasets from multiple releases and tasks
    all_datasets_list = []
    for release in releases:
        for task in tasks:
            try:
                dataset = EEGChallengeDataset(
                    release=release,
                    task=task,
                    mini=mini,
                    description_fields=[
                        "subject", "session", "run", "task",
                        "age", "gender", "sex", "externalizing",
                    ],
                    cache_dir=data_dir / f"{release}_{task}_mini" if mini else data_dir / f"{release}_{task}",
                )

                if len(dataset.datasets) > 0:
                    all_datasets_list.append(dataset)
                    print(f"  ✅ {release}/{task}: {len(dataset.datasets)} recordings")
                else:
                    print(f"  ⚠️ {release}/{task}: No recordings")
            except Exception as e:
                print(f"  ❌ {release}/{task}: Error - {str(e)}")
                continue

    if len(all_datasets_list) == 0:
        raise ValueError("No datasets loaded! Check releases, tasks, and data directory.")

    # Combine datasets
    all_datasets = BaseConcatDataset(all_datasets_list)
    print(f"\nTotal recordings loaded: {len(all_datasets.datasets)}")

    # Filter out recordings
    all_datasets = BaseConcatDataset([
        ds for ds in all_datasets.datasets
        if not ds.description.subject in sub_rm
        and ds.raw.n_times >= 4 * sfreq
        and len(ds.raw.ch_names) == 129
        and not math.isnan(ds.description["externalizing"])
    ])

    print(f"After filtering: {len(all_datasets.datasets)} recordings")

    # Get unique subjects for splitting
    subjects = list(set([ds.description.subject for ds in all_datasets.datasets]))
    print(f"Total subjects: {len(subjects)}")

    # Split subjects into train/val/test
    train_subj, valid_test_subject = train_test_split(
        subjects, test_size=(val_frac + test_frac),
        random_state=check_random_state(seed), shuffle=True
    )

    valid_subj, test_subj = train_test_split(
        valid_test_subject, test_size=test_frac / (val_frac + test_frac),
        random_state=check_random_state(seed + 1), shuffle=True
    )

    # Split datasets by subject
    train_datasets = [ds for ds in all_datasets.datasets if ds.description.subject in train_subj]
    val_datasets = [ds for ds in all_datasets.datasets if ds.description.subject in valid_subj]
    test_datasets = [ds for ds in all_datasets.datasets if ds.description.subject in test_subj]

    train_set = BaseConcatDataset(train_datasets)
    val_set = BaseConcatDataset(val_datasets)
    test_set = BaseConcatDataset(test_datasets)

    # Create fixed length windows for each split
    train_windows = create_fixed_length_windows(
        train_set,
        window_size_samples=int(window_size_s * sfreq),
        window_stride_samples=int(window_stride_s * sfreq),
        drop_last_window=True,
    )

    val_windows = create_fixed_length_windows(
        val_set,
        window_size_samples=int(window_size_s * sfreq),
        window_stride_samples=int(window_stride_s * sfreq),
        drop_last_window=True,
    )

    test_windows = create_fixed_length_windows(
        test_set,
        window_size_samples=int(window_size_s * sfreq),
        window_stride_samples=int(window_stride_s * sfreq),
        drop_last_window=True,
    )

    print(f"\nChallenge 2 (Multi-Task) - Train: {len(train_windows)}, Val: {len(val_windows)}, Test: {len(test_windows)}")
    print(f"Train subjects: {len(train_subj)}, Val subjects: {len(valid_subj)}, Test subjects: {len(test_subj)}")

    return {
        'train': train_windows,
        'val': val_windows,
        'test': test_windows
    }


def load_hbn_for_challenge2(
    data_dir,
    release_list=["R5"],
    mini=True,
    sfreq=100,
    window_size_s=4.0,
    window_stride_s=2.0,
    crop_size_s=2.0,
):
    """
    Load HBN dataset for Challenge 2 (Externalizing prediction).
    LEGACY function - kept for compatibility with existing code.
    Use load_hbn_for_challenge2_multi_task for multi-release/task support.

    Args:
        data_dir: Path to data directory
        release_list: List of releases to load
        mini: Whether to use mini version
        sfreq: Sampling frequency
        window_size_s: Window size in seconds
        window_stride_s: Window stride in seconds
        crop_size_s: Crop size in seconds

    Returns:
        Dataset with windows and externalizing labels
    """
    from braindecode.preprocessing import create_fixed_length_windows
    import math

    # Remove problematic subjects
    sub_rm = ["NDARWV769JM7", "NDARME789TD2", "NDARUA442ZVF", "NDARJP304NK1",
              "NDARTY128YLU", "NDARDW550GU6", "NDARLD243KRE", "NDARUJ292JXV", "NDARBA381JGH"]

    # Load datasets from multiple releases
    all_datasets_list = []
    for release in release_list:
        dataset = EEGChallengeDataset(
            release=release,
            task="contrastChangeDetection",  # Can use any task
            mini=mini,
            description_fields=[
                "subject", "session", "run", "task",
                "age", "gender", "sex", "externalizing",
            ],
            cache_dir=data_dir,
        )
        all_datasets_list.append(dataset)

    # Combine datasets
    all_datasets = BaseConcatDataset(all_datasets_list)

    # Filter out recordings
    all_datasets = BaseConcatDataset([
        ds for ds in all_datasets.datasets
        if not ds.description.subject in sub_rm
        and ds.raw.n_times >= 4 * sfreq
        and len(ds.raw.ch_names) == 129
        and not math.isnan(ds.description["externalizing"])
    ])

    # Create fixed length windows
    windows_ds = create_fixed_length_windows(
        all_datasets,
        window_size_samples=int(window_size_s * sfreq),
        window_stride_samples=int(window_stride_s * sfreq),
        drop_last_window=True,
    )

    print(f"Challenge 2 - Total windows: {len(windows_ds)}")

    return windows_ds


def convert_to_eegmamba_format(data, seq_len=1, patch_size=200):
    """
    Convert standard EEG format to EEGMamba input format.

    Args:
        data: (batch, n_channels, n_timepoints) or (n_channels, n_timepoints)
        seq_len: Number of segments
        patch_size: Points per patch

    Returns:
        data_reshaped: (batch, n_channels, seq_len, patch_size)
    """
    if len(data.shape) == 2:
        data = data.unsqueeze(0)  # Add batch dimension

    batch, n_channels, n_timepoints = data.shape

    # Ensure we have enough timepoints
    if n_timepoints < seq_len * patch_size:
        # Pad if necessary
        pad_length = seq_len * patch_size - n_timepoints
        data = torch.nn.functional.pad(data, (0, pad_length))
        n_timepoints = seq_len * patch_size
    elif n_timepoints > seq_len * patch_size:
        # Truncate if necessary
        data = data[:, :, :seq_len * patch_size]
        n_timepoints = seq_len * patch_size

    # Reshape to (batch, n_channels, seq_len, patch_size)
    data_reshaped = data.reshape(batch, n_channels, seq_len, patch_size)

    return data_reshaped


class EEGMambaPreprocessor:
    """
    Preprocessor for converting braindecode datasets to EEGMamba format.
    """
    def __init__(self, seq_len=1, patch_size=200, normalize=True):
        self.seq_len = seq_len
        self.patch_size = patch_size
        self.normalize = normalize

    def __call__(self, X, y=None):
        """
        Process a batch of data.

        Args:
            X: (batch, n_channels, n_timepoints) tensor or numpy array
            y: labels (optional)

        Returns:
            X_processed: (batch, n_channels, seq_len, patch_size)
            y: labels (unchanged)
        """
        # Convert to tensor if needed
        if not isinstance(X, torch.Tensor):
            X = torch.from_numpy(X).float()

        # Normalize if specified
        if self.normalize:
            # Per-channel z-score normalization
            mean = X.mean(dim=-1, keepdim=True)
            std = X.std(dim=-1, keepdim=True) + 1e-6
            X = (X - mean) / std

        # Convert to EEGMamba format
        X_processed = convert_to_eegmamba_format(X, self.seq_len, self.patch_size)

        if y is not None:
            return X_processed, y
        return X_processed


if __name__ == "__main__":
    # Test preprocessing
    data_dir = Path("data")

    print("Testing Challenge 1 preprocessing...")
    try:
        datasets_c1 = load_hbn_for_challenge1(data_dir, mini=True)
        print("Challenge 1 preprocessing successful!")
        print(f"Train size: {len(datasets_c1['train'])}")
    except Exception as e:
        print(f"Challenge 1 error: {e}")

    print("\nTesting Challenge 2 preprocessing...")
    try:
        dataset_c2 = load_hbn_for_challenge2(data_dir, mini=True)
        print("Challenge 2 preprocessing successful!")
        print(f"Dataset size: {len(dataset_c2)}")
    except Exception as e:
        print(f"Challenge 2 error: {e}")

    print("\nTesting format conversion...")
    mock_data = torch.randn(4, 129, 200)
    preprocessor = EEGMambaPreprocessor(seq_len=1, patch_size=200)
    processed = preprocessor(mock_data)
    print(f"Input shape: {mock_data.shape}")
    print(f"Output shape: {processed.shape}")
