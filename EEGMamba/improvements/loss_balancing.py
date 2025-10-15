"""
Loss Balancing Strategies for Multi-Task Learning

Implements various loss balancing methods:
1. Manual weighting
2. Uncertainty-based weighting (Kendall et al.)
3. GradNorm-inspired adaptive balancing
4. Equal weighting (baseline)

All methods are toggleable via command-line flags.
"""

import torch
import torch.nn as nn
from typing import Dict, Optional


class LossBalancer(nn.Module):
    """
    Balances multiple task losses during training.

    Supports multiple strategies:
    - 'equal': Simple average of all losses
    - 'manual': User-specified weights for each task
    - 'uncertainty': Learnable uncertainty-based weighting (Kendall et al.)
    - 'gradnorm': Gradient magnitude balancing
    """

    def __init__(
        self,
        task_names: list,
        strategy: str = 'equal',
        manual_weights: Optional[Dict[str, float]] = None,
        init_log_vars: Optional[Dict[str, float]] = None
    ):
        """
        Args:
            task_names: List of task names (e.g., ['regression', 'classification'])
            strategy: One of ['equal', 'manual', 'uncertainty', 'gradnorm']
            manual_weights: Dict of task_name -> weight (for 'manual' strategy)
            init_log_vars: Initial log variance for uncertainty weighting
        """
        super().__init__()

        self.task_names = task_names
        self.strategy = strategy
        self.num_tasks = len(task_names)

        # Manual weights
        if strategy == 'manual':
            if manual_weights is None:
                raise ValueError("manual_weights required for 'manual' strategy")
            self.manual_weights = manual_weights

        # Uncertainty-based weighting (learnable parameters)
        elif strategy == 'uncertainty':
            # log(σ²) for each task (learnable)
            if init_log_vars is None:
                init_log_vars = {name: 0.0 for name in task_names}

            self.log_vars = nn.ParameterDict({
                name: nn.Parameter(torch.tensor(init_log_vars[name]))
                for name in task_names
            })

        # GradNorm (requires tracking gradients)
        elif strategy == 'gradnorm':
            # Initialize equal weights, updated during training
            self.task_weights = {name: 1.0 for name in task_names}
            self.initial_losses = None  # Store first-epoch losses

    def forward(self, task_losses: Dict[str, torch.Tensor]) -> torch.Tensor:
        """
        Compute balanced total loss.

        Args:
            task_losses: Dict of task_name -> loss tensor

        Returns:
            Combined loss
        """
        if self.strategy == 'equal':
            return self._equal_weighting(task_losses)
        elif self.strategy == 'manual':
            return self._manual_weighting(task_losses)
        elif self.strategy == 'uncertainty':
            return self._uncertainty_weighting(task_losses)
        elif self.strategy == 'gradnorm':
            return self._gradnorm_weighting(task_losses)
        else:
            raise ValueError(f"Unknown strategy: {self.strategy}")

    def _equal_weighting(self, task_losses: Dict[str, torch.Tensor]) -> torch.Tensor:
        """Simple average of all losses."""
        return sum(task_losses.values()) / len(task_losses)

    def _manual_weighting(self, task_losses: Dict[str, torch.Tensor]) -> torch.Tensor:
        """Manually specified weights."""
        total_loss = 0.0
        for name, loss in task_losses.items():
            total_loss += self.manual_weights[name] * loss
        return total_loss

    def _uncertainty_weighting(self, task_losses: Dict[str, torch.Tensor]) -> torch.Tensor:
        """
        Uncertainty-based weighting (Kendall et al., 2018).

        Loss = (1 / (2σ²)) * L + log(σ²)

        The model learns task-specific uncertainties (σ²) that automatically
        weight the losses. Tasks with higher uncertainty get lower weight.
        """
        total_loss = 0.0

        for name, loss in task_losses.items():
            log_var = self.log_vars[name]

            # (1 / (2 * exp(log_var))) * loss + log_var
            precision = torch.exp(-log_var)
            total_loss += 0.5 * precision * loss + 0.5 * log_var

        return total_loss

    def _gradnorm_weighting(self, task_losses: Dict[str, torch.Tensor]) -> torch.Tensor:
        """
        GradNorm-inspired weighting.

        NOTE: Full GradNorm requires gradient computation per task.
        This is a simplified version using stored weights.
        For full implementation, use update_gradnorm_weights() method.
        """
        total_loss = 0.0
        for name, loss in task_losses.items():
            total_loss += self.task_weights[name] * loss
        return total_loss

    def update_gradnorm_weights(
        self,
        task_losses: Dict[str, torch.Tensor],
        shared_params: nn.Parameter,
        alpha: float = 1.5
    ):
        """
        Update GradNorm weights based on gradient magnitudes.

        Args:
            task_losses: Current task losses
            shared_params: Shared network parameters to compute gradients on
            alpha: GradNorm hyperparameter (controls adaptation rate)
        """
        # Store initial losses (first call only)
        if self.initial_losses is None:
            self.initial_losses = {
                name: loss.item() for name, loss in task_losses.items()
            }

        # Compute gradient norms for each task
        grad_norms = {}
        for name, loss in task_losses.items():
            # Compute gradient w.r.t. shared params
            grad = torch.autograd.grad(
                self.task_weights[name] * loss,
                shared_params,
                retain_graph=True,
                create_graph=False
            )[0]
            grad_norms[name] = torch.norm(grad).item()

        # Compute loss ratios (relative to initial)
        loss_ratios = {}
        for name, loss in task_losses.items():
            loss_ratios[name] = loss.item() / self.initial_losses[name]

        # Compute inverse training rates
        mean_loss_ratio = sum(loss_ratios.values()) / len(loss_ratios)
        inverse_train_rates = {
            name: (loss_ratios[name] / mean_loss_ratio) ** alpha
            for name in task_losses.keys()
        }

        # Update weights to match target gradient norms
        mean_grad_norm = sum(grad_norms.values()) / len(grad_norms)
        for name in task_losses.keys():
            target_grad_norm = mean_grad_norm * inverse_train_rates[name]

            # Adjust weight to match target
            self.task_weights[name] *= target_grad_norm / (grad_norms[name] + 1e-8)

        # Normalize weights to sum to num_tasks
        weight_sum = sum(self.task_weights.values())
        for name in self.task_weights.keys():
            self.task_weights[name] = (
                self.task_weights[name] * self.num_tasks / weight_sum
            )

    def get_current_weights(self) -> Dict[str, float]:
        """Get current task weights for logging."""
        if self.strategy == 'equal':
            return {name: 1.0 for name in self.task_names}
        elif self.strategy == 'manual':
            return self.manual_weights
        elif self.strategy == 'uncertainty':
            return {
                name: (0.5 * torch.exp(-log_var)).item()
                for name, log_var in self.log_vars.items()
            }
        elif self.strategy == 'gradnorm':
            return self.task_weights

    def get_uncertainties(self) -> Optional[Dict[str, float]]:
        """Get learned uncertainties (only for 'uncertainty' strategy)."""
        if self.strategy == 'uncertainty':
            return {
                name: torch.exp(0.5 * log_var).item()
                for name, log_var in self.log_vars.items()
            }
        return None


class MultiTaskLossConfig:
    """Predefined loss balancing configurations."""

    @staticmethod
    def equal():
        """Equal weighting (baseline)."""
        return {
            'strategy': 'equal',
            'manual_weights': None,
            'init_log_vars': None
        }

    @staticmethod
    def manual_challenge1():
        """
        Manual weights for Challenge 1.

        Challenge 1 has:
        - Regression (response time): NRMSE metric, 70% weight
        - Classification (success): Accuracy metric, 30% weight
        """
        return {
            'strategy': 'manual',
            'manual_weights': {
                'regression': 0.7,
                'classification': 0.3
            },
            'init_log_vars': None
        }

    @staticmethod
    def uncertainty():
        """Learnable uncertainty weighting (recommended)."""
        return {
            'strategy': 'uncertainty',
            'manual_weights': None,
            'init_log_vars': {
                'regression': 0.0,
                'classification': 0.0
            }
        }

    @staticmethod
    def gradnorm():
        """GradNorm adaptive balancing."""
        return {
            'strategy': 'gradnorm',
            'manual_weights': None,
            'init_log_vars': None
        }


# Example usage:
"""
# Create balancer
balancer = LossBalancer(
    task_names=['regression', 'classification'],
    strategy='uncertainty'
)

# In training loop:
task_losses = {
    'regression': mse_loss,
    'classification': ce_loss
}

# Compute balanced loss
total_loss = balancer(task_losses)

# Backward
total_loss.backward()

# Log current weights
weights = balancer.get_current_weights()
print(f"Task weights: {weights}")

# If using uncertainty, log learned uncertainties
uncertainties = balancer.get_uncertainties()
if uncertainties:
    print(f"Learned uncertainties: {uncertainties}")
"""
