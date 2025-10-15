"""
Ablation Study Runner for EEG Foundation Challenge

Runs multiple training experiments with different configurations:
- Baseline (no augmentation)
- Light augmentation
- Medium augmentation
- Heavy augmentation
- Recommended augmentation

Results are logged for comparison.
"""

import subprocess
import json
import pandas as pd
from pathlib import Path
from datetime import datetime


class AblationStudy:
    """Manages ablation study experiments."""

    def __init__(
        self,
        base_command: str,
        experiments: list,
        results_dir: str = 'ablation_results'
    ):
        """
        Args:
            base_command: Base command template
            experiments: List of experiment configs
            results_dir: Directory to save results
        """
        self.base_command = base_command
        self.experiments = experiments
        self.results_dir = Path(results_dir)
        self.results_dir.mkdir(parents=True, exist_ok=True)

    def run_experiment(self, exp_config: dict):
        """Run a single experiment."""
        print("="*80)
        print(f"RUNNING EXPERIMENT: {exp_config['name']}")
        print(f"Augmentation: {exp_config['augmentation']}")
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

        # Parse results from output
        results = self._parse_results(result.stdout)
        results['experiment'] = exp_config['name']
        results['augmentation'] = exp_config['augmentation']
        results['exit_code'] = result.returncode

        # Save config
        with open(exp_dir / 'config.json', 'w') as f:
            json.dump(exp_config, f, indent=2)

        # Save results
        with open(exp_dir / 'results.json', 'w') as f:
            json.dump(results, f, indent=2)

        return results

    def _parse_results(self, output: str) -> dict:
        """Parse final results from training output."""
        results = {
            'test_nrmse': None,
            'test_rmse': None,
            'best_epoch': None,
            'training_time': None
        }

        # Parse output for key metrics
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

        return results

    def run_all(self):
        """Run all experiments in the study."""
        all_results = []

        start_time = datetime.now()
        print(f"\n{'='*80}")
        print(f"STARTING ABLATION STUDY")
        print(f"Total experiments: {len(self.experiments)}")
        print(f"Start time: {start_time}")
        print(f"{'='*80}\n")

        for i, exp_config in enumerate(self.experiments, 1):
            print(f"\n{'='*80}")
            print(f"EXPERIMENT {i}/{len(self.experiments)}")
            print(f"{'='*80}\n")

            try:
                results = self.run_experiment(exp_config)
                all_results.append(results)

                print(f"\n✅ Experiment '{exp_config['name']}' completed")
                print(f"   Test NRMSE: {results['test_nrmse']}")
                print(f"   Best Epoch: {results['best_epoch']}")

            except Exception as e:
                print(f"\n❌ Experiment '{exp_config['name']}' failed: {e}")
                all_results.append({
                    'experiment': exp_config['name'],
                    'augmentation': exp_config['augmentation'],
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
        # Create DataFrame
        df = pd.DataFrame(results)

        # Save CSV
        df.to_csv(self.results_dir / 'summary.csv', index=False)

        # Save text report
        with open(self.results_dir / 'summary.txt', 'w') as f:
            f.write("="*80 + "\n")
            f.write("ABLATION STUDY SUMMARY\n")
            f.write("="*80 + "\n\n")
            f.write(f"Start time: {start_time}\n")
            f.write(f"End time: {end_time}\n")
            f.write(f"Total duration: {duration}\n")
            f.write(f"Total experiments: {len(results)}\n\n")

            f.write("="*80 + "\n")
            f.write("RESULTS BY AUGMENTATION\n")
            f.write("="*80 + "\n\n")

            # Sort by NRMSE
            df_sorted = df.sort_values('test_nrmse')

            for _, row in df_sorted.iterrows():
                f.write(f"\n{row['experiment']:20s} (aug={row['augmentation']:12s}):\n")
                f.write(f"  Test NRMSE: {row['test_nrmse']:.6f}\n")
                f.write(f"  Test RMSE:  {row.get('test_rmse', 'N/A')}\n")
                f.write(f"  Best Epoch: {row.get('best_epoch', 'N/A')}\n")

            # Best result
            best = df_sorted.iloc[0]
            f.write(f"\n{'='*80}\n")
            f.write(f"BEST RESULT: {best['experiment']}\n")
            f.write(f"Augmentation: {best['augmentation']}\n")
            f.write(f"Test NRMSE: {best['test_nrmse']:.6f}\n")
            f.write(f"{'='*80}\n")

        print(f"\n{'='*80}")
        print(f"ABLATION STUDY COMPLETE")
        print(f"Results saved to: {self.results_dir}")
        print(f"Total duration: {duration}")
        print(f"{'='*80}\n")


def create_challenge1_ablation():
    """Create Challenge 1 ablation study."""

    base_cmd = (
        "python EEGMamba/train_challenge1_multi_release.py "
        "--data_dir data "
        "--mini True "
        "--batch_size 128 "
        "--epochs 10 "  # Short for testing
        "--lr 1e-3 "
        "--cuda 0 "
        "--augmentation {augmentation} "
        "--experiment_name {name} "
        "--save_dir ablation_results/{name}"
    )

    experiments = [
        {'name': 'c1_baseline', 'augmentation': 'none'},
        {'name': 'c1_light', 'augmentation': 'light'},
        {'name': 'c1_medium', 'augmentation': 'medium'},
        {'name': 'c1_heavy', 'augmentation': 'heavy'},
        {'name': 'c1_recommended', 'augmentation': 'recommended'},
    ]

    return AblationStudy(
        base_command=base_cmd,
        experiments=experiments,
        results_dir='ablation_results/challenge1'
    )


def create_challenge2_ablation():
    """Create Challenge 2 ablation study."""

    base_cmd = (
        "python EEGMamba/train_challenge2_multi_release.py "
        "--data_dir data "
        "--mini True "
        "--batch_size 128 "
        "--epochs 10 "  # Short for testing
        "--lr 2e-3 "
        "--cuda 0 "
        "--augmentation {augmentation} "
        "--experiment_name {name} "
        "--save_dir ablation_results/{name}"
    )

    experiments = [
        {'name': 'c2_baseline', 'augmentation': 'none'},
        {'name': 'c2_light', 'augmentation': 'light'},
        {'name': 'c2_medium', 'augmentation': 'medium'},
        {'name': 'c2_heavy', 'augmentation': 'heavy'},
        {'name': 'c2_recommended', 'augmentation': 'recommended'},
    ]

    return AblationStudy(
        base_command=base_cmd,
        experiments=experiments,
        results_dir='ablation_results/challenge2'
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='Run ablation study')
    parser.add_argument('--challenge', type=str, choices=['1', '2', 'both'],
                        default='both', help='Which challenge to run')
    parser.add_argument('--quick', action='store_true',
                        help='Quick test (5 epochs)')

    args = parser.parse_args()

    if args.challenge in ['1', 'both']:
        print("\n" + "="*80)
        print("CHALLENGE 1 ABLATION STUDY")
        print("="*80 + "\n")

        study = create_challenge1_ablation()
        results_c1 = study.run_all()

    if args.challenge in ['2', 'both']:
        print("\n" + "="*80)
        print("CHALLENGE 2 ABLATION STUDY")
        print("="*80 + "\n")

        study = create_challenge2_ablation()
        results_c2 = study.run_all()

    print("\n✅ All ablation studies complete!")
