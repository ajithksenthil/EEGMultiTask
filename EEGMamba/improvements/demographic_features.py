"""
Demographic Feature Integration

Integrates demographic information (age, sex, etc.) into EEG models
to improve predictions.

Methods:
1. Concatenation: Concat demographics to features before final layer
2. FiLM (Feature-wise Linear Modulation): Modulate features based on demographics
3. Embedding: Learn embeddings for categorical demographics

Based on research showing demographics can improve EEG predictions,
especially for clinical/behavioral outcomes.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Optional, List


class DemographicEncoder(nn.Module):
    """
    Encodes demographic features for integration with EEG features.

    Handles:
    - Continuous features (age): Normalization + linear projection
    - Categorical features (sex, site): Embedding
    """

    def __init__(
        self,
        continuous_features: Optional[List[str]] = None,
        categorical_features: Optional[dict] = None,
        embedding_dim: int = 16,
        output_dim: int = 32
    ):
        """
        Args:
            continuous_features: List of continuous feature names (e.g., ['age'])
            categorical_features: Dict of {feature_name: num_categories}
                                  e.g., {'sex': 2, 'site': 4}
            embedding_dim: Embedding dimension for each categorical feature
            output_dim: Final demographic encoding dimension
        """
        super().__init__()

        self.continuous_features = continuous_features or []
        self.categorical_features = categorical_features or {}

        # Continuous feature processing
        if self.continuous_features:
            self.continuous_projection = nn.Linear(
                len(self.continuous_features),
                output_dim // 2 if self.categorical_features else output_dim
            )
            self.continuous_norm = nn.LayerNorm(
                len(self.continuous_features)
            )

        # Categorical feature embeddings
        if self.categorical_features:
            self.embeddings = nn.ModuleDict({
                name: nn.Embedding(num_cats, embedding_dim)
                for name, num_cats in self.categorical_features.items()
            })

            # Project concatenated embeddings
            total_emb_dim = len(self.categorical_features) * embedding_dim
            self.categorical_projection = nn.Linear(
                total_emb_dim,
                output_dim // 2 if self.continuous_features else output_dim
            )

        # Final projection to output_dim
        if self.continuous_features and self.categorical_features:
            self.final_projection = nn.Linear(output_dim, output_dim)

    def forward(self, demographic_dict: dict) -> torch.Tensor:
        """
        Args:
            demographic_dict: Dict with demographic info
                - Continuous: {'age': tensor of shape [batch_size]}
                - Categorical: {'sex': tensor of shape [batch_size] with int IDs}

        Returns:
            Demographic encoding [batch_size, output_dim]
        """
        batch_size = None
        encoded_parts = []

        # Process continuous features
        if self.continuous_features:
            cont_values = torch.stack([
                demographic_dict[name] for name in self.continuous_features
            ], dim=1)  # [batch_size, num_continuous]

            batch_size = cont_values.size(0)

            # Normalize and project
            cont_values = self.continuous_norm(cont_values)
            cont_encoded = self.continuous_projection(cont_values)
            encoded_parts.append(cont_encoded)

        # Process categorical features
        if self.categorical_features:
            cat_embeddings = []
            for name in self.categorical_features.keys():
                cat_ids = demographic_dict[name]  # [batch_size]
                if batch_size is None:
                    batch_size = cat_ids.size(0)
                emb = self.embeddings[name](cat_ids)  # [batch_size, embedding_dim]
                cat_embeddings.append(emb)

            # Concatenate all categorical embeddings
            cat_concat = torch.cat(cat_embeddings, dim=1)  # [batch_size, total_emb_dim]
            cat_encoded = self.categorical_projection(cat_concat)
            encoded_parts.append(cat_encoded)

        # Combine continuous and categorical
        if len(encoded_parts) == 2:
            combined = torch.cat(encoded_parts, dim=1)
            output = self.final_projection(combined)
        else:
            output = encoded_parts[0]

        return output


class FiLMLayer(nn.Module):
    """
    Feature-wise Linear Modulation (FiLM).

    Modulates features based on conditioning input (demographics).

    y = gamma * x + beta

    Where gamma and beta are learned from demographics.
    """

    def __init__(self, feature_dim: int, condition_dim: int):
        """
        Args:
            feature_dim: Dimension of features to modulate
            condition_dim: Dimension of conditioning input (demographics)
        """
        super().__init__()

        # Learn gamma and beta from demographics
        self.gamma_layer = nn.Linear(condition_dim, feature_dim)
        self.beta_layer = nn.Linear(condition_dim, feature_dim)

        # Initialize gamma to 1, beta to 0 (identity at start)
        nn.init.ones_(self.gamma_layer.weight)
        nn.init.zeros_(self.gamma_layer.bias)
        nn.init.zeros_(self.beta_layer.weight)
        nn.init.zeros_(self.beta_layer.bias)

    def forward(self, x: torch.Tensor, condition: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: Features to modulate [batch_size, feature_dim]
            condition: Conditioning input [batch_size, condition_dim]

        Returns:
            Modulated features [batch_size, feature_dim]
        """
        gamma = self.gamma_layer(condition)  # [batch_size, feature_dim]
        beta = self.beta_layer(condition)

        return gamma * x + beta


class DemographicIntegratedHead(nn.Module):
    """
    Task head that integrates demographic information.

    Supports multiple integration strategies:
    - 'concat': Concatenate demographics to EEG features
    - 'film': Use FiLM to modulate EEG features with demographics
    - 'none': No demographic integration (baseline)
    """

    def __init__(
        self,
        eeg_feature_dim: int,
        demographic_dim: int,
        output_dim: int,
        integration_method: str = 'concat',
        hidden_dims: List[int] = [256, 128],
        dropout: float = 0.3
    ):
        """
        Args:
            eeg_feature_dim: EEG feature dimension
            demographic_dim: Demographic encoding dimension
            output_dim: Output dimension (1 for regression, num_classes for classification)
            integration_method: 'concat', 'film', or 'none'
            hidden_dims: Hidden layer dimensions
            dropout: Dropout probability
        """
        super().__init__()

        self.integration_method = integration_method

        # Determine input dimension
        if integration_method == 'concat':
            input_dim = eeg_feature_dim + demographic_dim
        elif integration_method == 'film':
            input_dim = eeg_feature_dim
            self.film = FiLMLayer(eeg_feature_dim, demographic_dim)
        elif integration_method == 'none':
            input_dim = eeg_feature_dim
        else:
            raise ValueError(f"Unknown integration method: {integration_method}")

        # Build prediction head
        layers = []
        prev_dim = input_dim

        for hidden_dim in hidden_dims:
            layers.extend([
                nn.Linear(prev_dim, hidden_dim),
                nn.ReLU(),
                nn.Dropout(dropout)
            ])
            prev_dim = hidden_dim

        layers.append(nn.Linear(prev_dim, output_dim))

        self.head = nn.Sequential(*layers)

    def forward(
        self,
        eeg_features: torch.Tensor,
        demographic_features: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """
        Args:
            eeg_features: EEG features [batch_size, eeg_feature_dim]
            demographic_features: Demographic encoding [batch_size, demographic_dim]

        Returns:
            Predictions [batch_size, output_dim]
        """
        if self.integration_method == 'concat':
            # Concatenate demographics to EEG features
            if demographic_features is None:
                raise ValueError("demographic_features required for 'concat' method")
            combined = torch.cat([eeg_features, demographic_features], dim=1)
            return self.head(combined)

        elif self.integration_method == 'film':
            # Modulate EEG features with demographics
            if demographic_features is None:
                raise ValueError("demographic_features required for 'film' method")
            modulated = self.film(eeg_features, demographic_features)
            return self.head(modulated)

        elif self.integration_method == 'none':
            # No demographic integration
            return self.head(eeg_features)


class DemographicConfig:
    """Predefined configurations for demographic integration."""

    @staticmethod
    def disabled():
        """No demographic integration (baseline)."""
        return {
            'enabled': False,
            'integration_method': 'none',
            'continuous_features': [],
            'categorical_features': {},
            'demographic_dim': 0
        }

    @staticmethod
    def age_sex_concat():
        """Concatenate age and sex (simple approach)."""
        return {
            'enabled': True,
            'integration_method': 'concat',
            'continuous_features': ['age'],
            'categorical_features': {'sex': 2},  # Binary: 0=female, 1=male
            'demographic_dim': 32
        }

    @staticmethod
    def age_sex_film():
        """FiLM with age and sex (recommended)."""
        return {
            'enabled': True,
            'integration_method': 'film',
            'continuous_features': ['age'],
            'categorical_features': {'sex': 2},
            'demographic_dim': 32
        }

    @staticmethod
    def full_demographics():
        """Full demographic info (age, sex, site)."""
        return {
            'enabled': True,
            'integration_method': 'film',
            'continuous_features': ['age'],
            'categorical_features': {
                'sex': 2,
                'site': 4,  # Adjust based on actual number of sites
            },
            'demographic_dim': 64
        }


# Example usage:
"""
# Create demographic encoder
demo_encoder = DemographicEncoder(
    continuous_features=['age'],
    categorical_features={'sex': 2},
    output_dim=32
)

# Create task head with demographic integration
task_head = DemographicIntegratedHead(
    eeg_feature_dim=200,
    demographic_dim=32,
    output_dim=1,  # Regression
    integration_method='film'
)

# In forward pass:
demographic_dict = {
    'age': age_tensor,  # [batch_size]
    'sex': sex_tensor   # [batch_size] with {0, 1}
}

demographic_features = demo_encoder(demographic_dict)
predictions = task_head(eeg_features, demographic_features)
"""
