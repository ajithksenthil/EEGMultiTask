"""
Comprehensive Ablation Study Runner

Tests combinations of all algorithmic improvements:
1. Data augmentation (none/light/medium/heavy/recommended)
2. Loss balancing (equal/manual/uncertainty/gradnorm)
3. Domain adversarial (disabled/light/recommended/strong)
4. Demographics (disabled/concat/film/full)

Runs systematic experiments to find the best combination.
"""

import subprocess
import json
import pandas as pd
from pathlib import Path
from datetime import datetime
from itertools import product
from typing import List, Dict


class ComprehensiveAblation:
    """
    Manages comprehensive ablation experiments testing all improvements.
    """

    def __init__(
        self,
        base_command: str,
        results_dir: str = 'comprehensive_ablation_results'
    ):
        self.base_command = base_command
        self.results_dir = Path(results_dir)
        self.results_dir.mkdir(parents=True, exist_ok=True)

    def run_experiment(self, exp_config: dict) -> dict:
        """Run a single experiment with specific configuration."""
        print("="*80)
        print(f"RUNNING EXPERIMENT: {exp_config['name']}")
        print(f"Config: {json.dumps({k: v for k, v in exp_config.items() if k != 'name'}, indent=2)}")
        print("="*80)

        # Build command
        cmd = self.base_command.format(**exp_config)
        print(f"Command: {cmd}\n")

        # Run experiment
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True
        )

        # Save output
        exp_dir = self.results_dir / exp_config['name']
        exp_dir.mkdir(parents=True, exist_ok=True)

        with open(exp_dir / 'stdout.txt', 'w') as f:
            f.write(result.stdout)

        with open(exp_dir / 'stderr.txt', 'w') as f:
            f.write(result.stderr)

        # Parse results
        results = self._parse_results(result.stdout)
        results['experiment'] = exp_config['name']
        results['config'] = {k: v for k, v in exp_config.items() if k != 'name'}
        results['exit_code'] = result.returncode

        # Save results
        with open(exp_dir / 'config.json', 'w') as f:
            json.dump(exp_config, f, indent=2)

        with open(exp_dir / 'results.json', 'w') as f:
            json.dump(results, f, indent=2)

        return results

    def _parse_results(self, output: str) -> dict:
        """Parse final results from training output."""
        results = {
            'test_nrmse': None,
            'test_rmse': None,
            'best_epoch': None,
            'val_nrmse': None
        }

        for line in output.split('\n'):
            if 'Test NRMSE (OFFICIAL):' in line:
                try:
                    results['test_nrmse'] = float(line.split(':')[-1].strip())
                except:
                    pass
            elif 'Test RMSE:' in line:
                try:
                    results['test_rmse'] = float(line.split(':')[-1].strip())
                except:
                    pass
            elif 'Best epoch:' in line:
                try:
                    results['best_epoch'] = int(line.split(':')[-1].split(',')[0].strip())
                except:
                    pass
            elif 'Best Val NRMSE:' in line:
                try:
                    results['val_nrmse'] = float(line.split(':')[-1].strip())
                except:
                    pass

        return results

    def run_all(self, experiments: List[dict]) -> List[dict]:
        """Run all experiments."""
        all_results = []
        start_time = datetime.now()

        print(f"\n{'='*80}")
        print(f"COMPREHENSIVE ABLATION STUDY")
        print(f"Total experiments: {len(experiments)}")
        print(f"Start time: {start_time}")
        print(f"{'='*80}\n")

        for i, exp_config in enumerate(experiments, 1):
            print(f"\n{'='*80}")
            print(f"EXPERIMENT {i}/{len(experiments)}")
            print(f"{'='*80}\n")

            try:
                results = self.run_experiment(exp_config)
                all_results.append(results)

                print(f"\n✅ Experiment '{exp_config['name']}' completed")
                print(f"   Test NRMSE: {results['test_nrmse']}")

            except Exception as e:
                print(f"\n❌ Experiment '{exp_config['name']}' failed: {e}")
                all_results.append({
                    'experiment': exp_config['name'],
                    'config': exp_config,
                    'test_nrmse': None,
                    'error': str(e)
                })

        end_time = datetime.now()
        duration = end_time - start_time

        # Save summary
        self._save_summary(all_results, start_time, end_time, duration)

        return all_results

    def _save_summary(self, results: list, start_time, end_time, duration):
        """Save summary of all experiments."""
        # Flatten config for CSV
        rows = []
        for r in results:
            row = {
                'experiment': r['experiment'],
                'test_nrmse': r.get('test_nrmse'),
                'val_nrmse': r.get('val_nrmse'),
                'test_rmse': r.get('test_rmse'),
                'best_epoch': r.get('best_epoch'),
            }
            # Add config details
            if 'config' in r:
                row.update(r['config'])
            rows.append(row)

        df = pd.DataFrame(rows)

        # Save CSV
        df.to_csv(self.results_dir / 'summary.csv', index=False)

        # Save text report
        with open(self.results_dir / 'summary.txt', 'w') as f:
            f.write("="*80 + "\n")
            f.write("COMPREHENSIVE ABLATION STUDY SUMMARY\n")
            f.write("="*80 + "\n\n")
            f.write(f"Start time: {start_time}\n")
            f.write(f"End time: {end_time}\n")
            f.write(f"Total duration: {duration}\n")
            f.write(f"Total experiments: {len(results)}\n\n")

            # Sort by NRMSE
            df_sorted = df.sort_values('test_nrmse')

            f.write("="*80 + "\n")
            f.write("TOP 10 CONFIGURATIONS\n")
            f.write("="*80 + "\n\n")

            for i, (_, row) in enumerate(df_sorted.head(10).iterrows(), 1):
                f.write(f"{i}. {row['experiment']}\n")
                f.write(f"   Test NRMSE: {row['test_nrmse']:.6f}\n")
                f.write(f"   Augmentation: {row.get('augmentation', 'N/A')}\n")
                f.write(f"   Loss Balance: {row.get('loss_balance', 'N/A')}\n")
                f.write(f"   Domain Adv: {row.get('domain_adv', 'N/A')}\n")
                f.write(f"   Demographics: {row.get('demographics', 'N/A')}\n\n")

            # Best result
            best = df_sorted.iloc[0]
            f.write(f"\n{'='*80}\n")
            f.write(f"BEST CONFIGURATION: {best['experiment']}\n")
            f.write(f"Test NRMSE: {best['test_nrmse']:.6f}\n")
            f.write(f"{'='*80}\n")

        print(f"\n{'='*80}")
        print(f"COMPREHENSIVE ABLATION COMPLETE")
        print(f"Results saved to: {self.results_dir}")
        print(f"Total duration: {duration}")
        print(f"{'='*80}\n")


def create_staged_experiments_challenge1():
    """
    Create staged experiments for Challenge 1.

    Stage 1: Test each improvement individually
    Stage 2: Test best combinations
    Stage 3: Full optimization
    """

    # Base configuration
    base_cmd = (
        "python EEGMamba/train_challenge1_multi_release.py "
        "--data_dir data "
        "--mini True "
        "--batch_size 128 "
        "--epochs 10 "  # Quick test
        "--lr 1e-3 "
        "--cuda 0 "
        "--augmentation {augmentation} "
        "--loss_balance {loss_balance} "
        "--domain_adv {domain_adv} "
        "--demographics {demographics} "
        "--experiment_name {name} "
        "--save_dir comprehensive_ablation_results/{name}"
    )

    experiments = []

    # ========================================
    # STAGE 1: Individual improvements
    # ========================================

    # Baseline (no improvements)
    experiments.append({
        'name': 'c1_baseline',
        'augmentation': 'none',
        'loss_balance': 'equal',
        'domain_adv': 'disabled',
        'demographics': 'disabled'
    })

    # Test augmentations
    for aug in ['light', 'medium', 'heavy', 'recommended']:
        experiments.append({
            'name': f'c1_aug_{aug}',
            'augmentation': aug,
            'loss_balance': 'equal',
            'domain_adv': 'disabled',
            'demographics': 'disabled'
        })

    # Test loss balancing
    for lb in ['manual', 'uncertainty']:
        experiments.append({
            'name': f'c1_loss_{lb}',
            'augmentation': 'none',
            'loss_balance': lb,
            'domain_adv': 'disabled',
            'demographics': 'disabled'
        })

    # Test domain adversarial
    for da in ['light', 'recommended', 'strong']:
        experiments.append({
            'name': f'c1_domain_{da}',
            'augmentation': 'none',
            'loss_balance': 'equal',
            'domain_adv': da,
            'demographics': 'disabled'
        })

    # Test demographics
    for demo in ['concat', 'film']:
        experiments.append({
            'name': f'c1_demo_{demo}',
            'augmentation': 'none',
            'loss_balance': 'equal',
            'domain_adv': 'disabled',
            'demographics': demo
        })

    # ========================================
    # STAGE 2: Promising combinations
    # ========================================

    # Best augmentation + best loss balancing
    experiments.append({
        'name': 'c1_aug_recommended_loss_uncertainty',
        'augmentation': 'recommended',
        'loss_balance': 'uncertainty',
        'domain_adv': 'disabled',
        'demographics': 'disabled'
    })

    # Best augmentation + domain adversarial
    experiments.append({
        'name': 'c1_aug_recommended_domain_recommended',
        'augmentation': 'recommended',
        'loss_balance': 'equal',
        'domain_adv': 'recommended',
        'demographics': 'disabled'
    })

    # Best augmentation + demographics
    experiments.append({
        'name': 'c1_aug_recommended_demo_film',
        'augmentation': 'recommended',
        'loss_balance': 'equal',
        'domain_adv': 'disabled',
        'demographics': 'film'
    })

    # ========================================
    # STAGE 3: Full combinations
    # ========================================

    # All recommended settings
    experiments.append({
        'name': 'c1_all_recommended',
        'augmentation': 'recommended',
        'loss_balance': 'uncertainty',
        'domain_adv': 'recommended',
        'demographics': 'film'
    })

    # Conservative combination
    experiments.append({
        'name': 'c1_conservative',
        'augmentation': 'medium',
        'loss_balance': 'manual',
        'domain_adv': 'light',
        'demographics': 'concat'
    })

    # Aggressive combination
    experiments.append({
        'name': 'c1_aggressive',
        'augmentation': 'heavy',
        'loss_balance': 'uncertainty',
        'domain_adv': 'strong',
        'demographics': 'film'
    })

    return base_cmd, experiments


def create_quick_test_experiments():
    """
    Create minimal set of experiments for quick testing.

    Tests just the most promising configurations.
    """
    base_cmd = (
        "python EEGMamba/train_challenge1_multi_release.py "
        "--data_dir data "
        "--mini True "
        "--batch_size 128 "
        "--epochs 5 "  # Very quick
        "--lr 1e-3 "
        "--cuda 0 "
        "--augmentation {augmentation} "
        "--loss_balance {loss_balance} "
        "--domain_adv {domain_adv} "
        "--demographics {demographics} "
        "--experiment_name {name} "
        "--save_dir comprehensive_ablation_results/quick/{name}"
    )

    experiments = [
        # Baseline
        {
            'name': 'baseline',
            'augmentation': 'none',
            'loss_balance': 'equal',
            'domain_adv': 'disabled',
            'demographics': 'disabled'
        },
        # Best from research
        {
            'name': 'recommended',
            'augmentation': 'recommended',
            'loss_balance': 'uncertainty',
            'domain_adv': 'recommended',
            'demographics': 'film'
        },
        # Conservative
        {
            'name': 'conservative',
            'augmentation': 'medium',
            'loss_balance': 'manual',
            'domain_adv': 'light',
            'demographics': 'concat'
        }
    ]

    return base_cmd, experiments


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='Run comprehensive ablation study')
    parser.add_argument('--mode', type=str, choices=['quick', 'staged', 'full'],
                        default='quick',
                        help='Experiment mode: quick (3 configs), staged (25+ configs), full (100+ configs)')
    parser.add_argument('--challenge', type=str, choices=['1', '2', 'both'],
                        default='1', help='Which challenge to run')

    args = parser.parse_args()

    if args.mode == 'quick':
        base_cmd, experiments = create_quick_test_experiments()
        print(f"\n🚀 Running QUICK ablation study ({len(experiments)} experiments)")

    elif args.mode == 'staged':
        base_cmd, experiments = create_staged_experiments_challenge1()
        print(f"\n🚀 Running STAGED ablation study ({len(experiments)} experiments)")

    else:
        print("❌ Full mode not yet implemented. Use 'quick' or 'staged'.")
        exit(1)

    # Run ablation
    study = ComprehensiveAblation(
        base_command=base_cmd,
        results_dir=f'comprehensive_ablation_results/{args.mode}'
    )

    results = study.run_all(experiments)

    print(f"\n✅ Ablation study complete!")
    print(f"📊 Results saved to: comprehensive_ablation_results/{args.mode}/")
    print(f"\n💡 To view results:")
    print(f"   cat comprehensive_ablation_results/{args.mode}/summary.txt")
