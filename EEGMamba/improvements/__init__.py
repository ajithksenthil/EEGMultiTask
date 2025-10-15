"""
Algorithmic Improvements for EEG Multi-Task Learning

This module contains research-backed improvements for the EEG Foundation Challenge:

1. Data Augmentation (augmentation/)
   - Noise injection, scaling, temporal shifts, time warping, channel dropout
   - 5 preset configurations: none, light, medium, heavy, recommended

2. Loss Balancing (loss_balancing.py)
   - Equal weighting (baseline)
   - Manual weighting
   - Uncertainty-based weighting (learnable)
   - GradNorm (gradient balancing)

3. Domain Adversarial Training (domain_adversarial.py)
   - Gradient reversal layers
   - Subject-invariant feature learning
   - Configurable adversarial strength

4. Demographic Integration (demographic_features.py)
   - Age, sex, site information
   - Concatenation or FiLM (Feature-wise Linear Modulation)
   - Learnable embeddings for categorical features

All improvements are modular and toggleable via command-line flags
for easy ablation studies.
"""

from .loss_balancing import (
    LossBalancer,
    MultiTaskLossConfig
)

from .domain_adversarial import (
    GradientReversalLayer,
    DomainClassifier,
    DomainAdversarialNetwork,
    SubjectInvariantLoss,
    DomainAdversarialConfig
)

from .demographic_features import (
    DemographicEncoder,
    FiLMLayer,
    DemographicIntegratedHead,
    DemographicConfig
)

__all__ = [
    # Loss balancing
    'LossBalancer',
    'MultiTaskLossConfig',

    # Domain adversarial
    'GradientReversalLayer',
    'DomainClassifier',
    'DomainAdversarialNetwork',
    'SubjectInvariantLoss',
    'DomainAdversarialConfig',

    # Demographics
    'DemographicEncoder',
    'FiLMLayer',
    'DemographicIntegratedHead',
    'DemographicConfig',
]
