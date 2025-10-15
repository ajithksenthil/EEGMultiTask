"""
Domain Adversarial Training for Subject-Invariant EEG Features

Implements domain adversarial neural network (DANN) components
to encourage subject-invariant representations.

Based on:
- Ganin et al., "Domain-Adversarial Training of Neural Networks" (2016)
- Applied to EEG cross-subject generalization

Key idea: Add a domain classifier that tries to predict subject ID
from features, and use gradient reversal to train the feature extractor
to fool the domain classifier (making features subject-invariant).
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Optional


class GradientReversalFunction(torch.autograd.Function):
    """
    Gradient Reversal Layer (GRL).

    Forward: Identity (x -> x)
    Backward: Negates gradients (dx -> -lambda * dx)

    This allows the feature extractor to learn features that:
    1. Are predictive of the task (main objective)
    2. Are NOT predictive of the domain (adversarial objective)
    """

    @staticmethod
    def forward(ctx, x, lambda_):
        ctx.lambda_ = lambda_
        return x.view_as(x)

    @staticmethod
    def backward(ctx, grad_output):
        return grad_output.neg() * ctx.lambda_, None


class GradientReversalLayer(nn.Module):
    """Gradient Reversal Layer wrapper."""

    def __init__(self, lambda_: float = 1.0):
        """
        Args:
            lambda_: Gradient reversal strength (0.0 = no reversal, 1.0 = full reversal)
        """
        super().__init__()
        self.lambda_ = lambda_

    def forward(self, x):
        return GradientReversalFunction.apply(x, self.lambda_)

    def set_lambda(self, lambda_: float):
        """Update gradient reversal strength (can be scheduled during training)."""
        self.lambda_ = lambda_


class DomainClassifier(nn.Module):
    """
    Domain (subject) classifier for adversarial training.

    Takes feature representations and tries to predict which
    subject/domain the data came from.
    """

    def __init__(
        self,
        input_dim: int,
        num_domains: int,
        hidden_dims: list = [256, 128],
        dropout: float = 0.3
    ):
        """
        Args:
            input_dim: Feature dimension from encoder
            num_domains: Number of subjects/domains
            hidden_dims: Hidden layer dimensions
            dropout: Dropout probability
        """
        super().__init__()

        layers = []
        prev_dim = input_dim

        for hidden_dim in hidden_dims:
            layers.extend([
                nn.Linear(prev_dim, hidden_dim),
                nn.BatchNorm1d(hidden_dim),
                nn.ReLU(),
                nn.Dropout(dropout)
            ])
            prev_dim = hidden_dim

        # Final classification layer
        layers.append(nn.Linear(prev_dim, num_domains))

        self.classifier = nn.Sequential(*layers)

    def forward(self, x):
        """
        Args:
            x: Features [batch_size, input_dim]

        Returns:
            Domain logits [batch_size, num_domains]
        """
        return self.classifier(x)


class DomainAdversarialNetwork(nn.Module):
    """
    Domain Adversarial Neural Network wrapper.

    Combines:
    1. Feature extractor (shared encoder)
    2. Task predictor (main task head)
    3. Domain classifier (adversarial head with gradient reversal)
    """

    def __init__(
        self,
        feature_extractor: nn.Module,
        task_predictor: nn.Module,
        num_domains: int,
        feature_dim: int,
        domain_hidden_dims: list = [256, 128],
        domain_dropout: float = 0.3,
        lambda_init: float = 0.0,
        lambda_max: float = 1.0
    ):
        """
        Args:
            feature_extractor: Encoder network (e.g., EEGMamba backbone)
            task_predictor: Task head (e.g., regression/classification)
            num_domains: Number of subjects/domains
            feature_dim: Dimension of features from encoder
            domain_hidden_dims: Hidden dims for domain classifier
            domain_dropout: Dropout for domain classifier
            lambda_init: Initial gradient reversal strength
            lambda_max: Maximum gradient reversal strength
        """
        super().__init__()

        self.feature_extractor = feature_extractor
        self.task_predictor = task_predictor

        # Gradient reversal layer
        self.grl = GradientReversalLayer(lambda_init)
        self.lambda_max = lambda_max

        # Domain classifier
        self.domain_classifier = DomainClassifier(
            input_dim=feature_dim,
            num_domains=num_domains,
            hidden_dims=domain_hidden_dims,
            dropout=domain_dropout
        )

    def forward(self, x, return_domain_logits=False):
        """
        Args:
            x: Input EEG [batch_size, channels, time]
            return_domain_logits: If True, also return domain predictions

        Returns:
            task_output: Task predictions
            domain_logits: (optional) Domain predictions
        """
        # Extract features
        features = self.feature_extractor(x)

        # Task prediction (normal path)
        task_output = self.task_predictor(features)

        if return_domain_logits:
            # Domain prediction (adversarial path with gradient reversal)
            reversed_features = self.grl(features)
            domain_logits = self.domain_classifier(reversed_features)
            return task_output, domain_logits

        return task_output

    def update_lambda(self, progress: float):
        """
        Update gradient reversal strength based on training progress.

        Common schedule: lambda = 2 / (1 + exp(-10 * progress)) - 1

        Args:
            progress: Training progress in [0, 1] (e.g., current_epoch / total_epochs)
        """
        # Gradual increase from 0 to lambda_max
        lambda_ = self.lambda_max * (2.0 / (1.0 + torch.exp(torch.tensor(-10.0 * progress))) - 1.0)
        self.grl.set_lambda(lambda_.item())


class SubjectInvariantLoss(nn.Module):
    """
    Combined loss for domain adversarial training.

    Loss = task_loss + alpha * domain_loss

    Where domain_loss encourages domain confusion (via gradient reversal).
    """

    def __init__(
        self,
        task_criterion: nn.Module,
        domain_weight: float = 1.0,
        use_label_smoothing: bool = False,
        smoothing: float = 0.1
    ):
        """
        Args:
            task_criterion: Loss for main task (e.g., MSELoss, CrossEntropyLoss)
            domain_weight: Weight for domain adversarial loss
            use_label_smoothing: Use label smoothing for domain classification
            smoothing: Label smoothing amount
        """
        super().__init__()

        self.task_criterion = task_criterion
        self.domain_weight = domain_weight

        if use_label_smoothing:
            # Label smoothing can help domain classifier training
            self.domain_criterion = nn.CrossEntropyLoss(label_smoothing=smoothing)
        else:
            self.domain_criterion = nn.CrossEntropyLoss()

    def forward(
        self,
        task_output,
        task_target,
        domain_logits,
        domain_labels,
        return_components: bool = False
    ):
        """
        Args:
            task_output: Task predictions
            task_target: Task ground truth
            domain_logits: Domain predictions
            domain_labels: Subject IDs
            return_components: If True, return individual loss components

        Returns:
            total_loss or (total_loss, task_loss, domain_loss)
        """
        # Task loss (main objective)
        task_loss = self.task_criterion(task_output, task_target)

        # Domain loss (adversarial objective)
        # Note: Gradient reversal happens in forward pass,
        # so we just use standard classification loss here
        domain_loss = self.domain_criterion(domain_logits, domain_labels)

        # Combined loss
        total_loss = task_loss + self.domain_weight * domain_loss

        if return_components:
            return total_loss, task_loss, domain_loss

        return total_loss


class DomainAdversarialConfig:
    """Predefined configurations for domain adversarial training."""

    @staticmethod
    def disabled():
        """No domain adversarial training (baseline)."""
        return {
            'enabled': False,
            'lambda_init': 0.0,
            'lambda_max': 0.0,
            'domain_weight': 0.0,
            'domain_hidden_dims': [256, 128],
            'domain_dropout': 0.3
        }

    @staticmethod
    def light():
        """Light domain adversarial regularization."""
        return {
            'enabled': True,
            'lambda_init': 0.0,
            'lambda_max': 0.5,  # Moderate gradient reversal
            'domain_weight': 0.3,  # Low domain loss weight
            'domain_hidden_dims': [128],  # Small domain classifier
            'domain_dropout': 0.5
        }

    @staticmethod
    def recommended():
        """Recommended domain adversarial configuration."""
        return {
            'enabled': True,
            'lambda_init': 0.0,
            'lambda_max': 1.0,  # Full gradient reversal
            'domain_weight': 0.5,  # Balanced domain loss
            'domain_hidden_dims': [256, 128],
            'domain_dropout': 0.3
        }

    @staticmethod
    def strong():
        """Strong domain adversarial training."""
        return {
            'enabled': True,
            'lambda_init': 0.0,
            'lambda_max': 1.5,  # Strong gradient reversal
            'domain_weight': 1.0,  # Equal weight to domain loss
            'domain_hidden_dims': [512, 256, 128],  # Larger domain classifier
            'domain_dropout': 0.2
        }


# Example usage:
"""
# Create domain adversarial network
dann = DomainAdversarialNetwork(
    feature_extractor=eeg_encoder,
    task_predictor=regression_head,
    num_domains=num_subjects,
    feature_dim=200,
    lambda_init=0.0,
    lambda_max=1.0
)

# Create combined loss
criterion = SubjectInvariantLoss(
    task_criterion=nn.MSELoss(),
    domain_weight=0.5
)

# Training loop
for epoch in range(num_epochs):
    # Update lambda schedule
    progress = epoch / num_epochs
    dann.update_lambda(progress)

    for batch in dataloader:
        x, y, subject_ids = batch

        # Forward pass
        task_output, domain_logits = dann(x, return_domain_logits=True)

        # Compute loss
        loss, task_loss, domain_loss = criterion(
            task_output, y, domain_logits, subject_ids,
            return_components=True
        )

        # Backward
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        # Log
        print(f"Task: {task_loss:.4f}, Domain: {domain_loss:.4f}, Lambda: {dann.grl.lambda_:.4f}")
"""
