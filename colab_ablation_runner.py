"""
Automated Ablation Study Runner for Google Colab

This script automates the entire ablation study process:
1. Runs experiments sequentially in Colab
2. Saves checkpoints after each experiment
3. Tracks progress and results
4. Handles interruptions and resumption
5. Generates final recommendations

Designed to run in Colab notebooks with GPU runtime.
"""

import json
import time
import subprocess
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
import torch


class ColabAblationRunner:
    """
    Manages automated ablation studies in Google Colab.

    Features:
    - Sequential experiment execution
    - Progress tracking with checkpointing
    - Automatic result analysis
    - Resumption after interruptions
    - Final model recommendation
    """

    def __init__(
        self,
        base_command: str,
        experiments: List[dict],
        results_dir: str = 'ablation_results',
        checkpoint_file: str = 'ablation_checkpoint.json',
        drive_sync: bool = True
    ):
        """
        Args:
            base_command: Base training command template
            experiments: List of experiment configurations
            results_dir: Directory to save results
            checkpoint_file: File to track progress
            drive_sync: Whether to sync to Google Drive
        """
        self.base_command = base_command
        self.experiments = experiments
        self.results_dir = Path(results_dir)
        self.results_dir.mkdir(parents=True, exist_ok=True)

        self.checkpoint_file = Path(checkpoint_file)
        self.drive_sync = drive_sync

        # Load checkpoint if exists
        self.checkpoint = self._load_checkpoint()

    def _load_checkpoint(self) -> dict:
        """Load checkpoint to resume interrupted ablation."""
        if self.checkpoint_file.exists():
            with open(self.checkpoint_file, 'r') as f:
                checkpoint = json.load(f)
            print(f"📂 Loaded checkpoint: {checkpoint['completed']}/{checkpoint['total']} experiments completed")
            return checkpoint
        else:
            return {
                'completed': 0,
                'total': len(self.experiments),
                'completed_experiments': [],
                'results': [],
                'start_time': datetime.now().isoformat()
            }

    def _save_checkpoint(self):
        """Save checkpoint."""
        with open(self.checkpoint_file, 'w') as f:
            json.dump(self.checkpoint, f, indent=2)

        # Sync to Drive if enabled
        if self.drive_sync:
            self._sync_to_drive()

    def _sync_to_drive(self):
        """Sync results to Google Drive."""
        try:
            # Copy entire results dir to Drive
            subprocess.run(
                f"cp -r {self.results_dir} /content/drive/MyDrive/EEG_Ablation_Backup/",
                shell=True,
                check=False
            )
            print("☁️  Synced to Google Drive")
        except Exception as e:
            print(f"⚠️  Drive sync failed: {e}")

    def run_experiment(self, exp_config: dict, exp_idx: int) -> Optional[dict]:
        """
        Run a single experiment.

        Args:
            exp_config: Experiment configuration
            exp_idx: Experiment index (for tracking)

        Returns:
            Results dict or None if failed
        """
        exp_name = exp_config['name']

        # Skip if already completed
        if exp_name in self.checkpoint['completed_experiments']:
            print(f"⏭️  Skipping {exp_name} (already completed)")
            # Load cached results
            result_file = self.results_dir / exp_name / 'results.json'
            if result_file.exists():
                with open(result_file, 'r') as f:
                    return json.load(f)
            return None

        print("\n" + "="*80)
        print(f"🚀 EXPERIMENT {exp_idx + 1}/{len(self.experiments)}: {exp_name}")
        print("="*80)
        print(f"Config: {json.dumps({k: v for k, v in exp_config.items() if k != 'name'}, indent=2)}")
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        # Create experiment directory
        exp_dir = self.results_dir / exp_name
        exp_dir.mkdir(parents=True, exist_ok=True)

        # Build command
        cmd = self.base_command.format(**exp_config)
        print(f"\nCommand: {cmd}\n")

        # Save config
        with open(exp_dir / 'config.json', 'w') as f:
            json.dump(exp_config, f, indent=2)

        # Run training
        start_time = time.time()

        try:
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                timeout=7200  # 2 hour timeout per experiment
            )

            duration = time.time() - start_time

            # Save outputs
            with open(exp_dir / 'stdout.txt', 'w') as f:
                f.write(result.stdout)

            with open(exp_dir / 'stderr.txt', 'w') as f:
                f.write(result.stderr)

            # Parse results
            results = self._parse_results(result.stdout)
            results.update({
                'experiment': exp_name,
                'config': exp_config,
                'duration_seconds': duration,
                'exit_code': result.returncode,
                'success': result.returncode == 0,
                'timestamp': datetime.now().isoformat()
            })

            # Save results
            with open(exp_dir / 'results.json', 'w') as f:
                json.dump(results, f, indent=2)

            # Update checkpoint
            self.checkpoint['completed'] += 1
            self.checkpoint['completed_experiments'].append(exp_name)
            self.checkpoint['results'].append(results)
            self._save_checkpoint()

            # Print summary
            print(f"\n✅ Completed in {duration/60:.1f} minutes")
            if results.get('test_nrmse'):
                print(f"   Test NRMSE: {results['test_nrmse']:.6f}")
            print(f"   Progress: {self.checkpoint['completed']}/{len(self.experiments)}")

            return results

        except subprocess.TimeoutExpired:
            print(f"\n⏰ TIMEOUT after 2 hours - skipping {exp_name}")
            return None

        except Exception as e:
            print(f"\n❌ ERROR: {e}")
            return None

    def _parse_results(self, output: str) -> dict:
        """Parse training output for key metrics."""
        results = {
            'test_nrmse': None,
            'test_rmse': None,
            'val_nrmse': None,
            'best_epoch': None
        }

        for line in output.split('\n'):
            if 'Test NRMSE (OFFICIAL):' in line:
                try:
                    results['test_nrmse'] = float(line.split(':')[-1].strip())
                except:
                    pass
            elif 'Test RMSE:' in line and not results['test_rmse']:
                try:
                    results['test_rmse'] = float(line.split(':')[-1].strip())
                except:
                    pass
            elif 'Best Val NRMSE:' in line:
                try:
                    results['val_nrmse'] = float(line.split(':')[-1].strip())
                except:
                    pass
            elif 'Best epoch:' in line:
                try:
                    results['best_epoch'] = int(line.split(':')[-1].split(',')[0].strip())
                except:
                    pass

        return results

    def run_all(self) -> List[dict]:
        """Run all experiments with progress tracking."""
        print("\n" + "="*80)
        print("🎯 AUTOMATED ABLATION STUDY")
        print("="*80)
        print(f"Total experiments: {len(self.experiments)}")
        print(f"Already completed: {self.checkpoint['completed']}")
        print(f"Remaining: {len(self.experiments) - self.checkpoint['completed']}")
        print(f"Results directory: {self.results_dir}")
        print(f"Drive sync: {'Enabled' if self.drive_sync else 'Disabled'}")
        print("="*80 + "\n")

        # Check GPU availability
        if torch.cuda.is_available():
            gpu_name = torch.cuda.get_device_name(0)
            print(f"🎮 GPU: {gpu_name}")
            print(f"   Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB\n")
        else:
            print("⚠️  WARNING: No GPU detected! Training will be very slow.\n")

        # Run experiments
        for i, exp_config in enumerate(self.experiments):
            result = self.run_experiment(exp_config, i)

            # Sync to Drive after each experiment
            if self.drive_sync:
                self._sync_to_drive()

            # Small delay between experiments
            time.sleep(2)

        # Generate final summary
        self._generate_summary()

        return self.checkpoint['results']

    def _generate_summary(self):
        """Generate comprehensive summary of all results."""
        print("\n" + "="*80)
        print("📊 GENERATING FINAL SUMMARY")
        print("="*80 + "\n")

        results = self.checkpoint['results']

        # Create DataFrame
        rows = []
        for r in results:
            if not r:
                continue

            row = {
                'experiment': r['experiment'],
                'test_nrmse': r.get('test_nrmse'),
                'val_nrmse': r.get('val_nrmse'),
                'best_epoch': r.get('best_epoch'),
                'duration_min': r.get('duration_seconds', 0) / 60,
                'success': r.get('success', False)
            }

            # Add config details
            if 'config' in r:
                config = r['config']
                row['augmentation'] = config.get('augmentation', 'N/A')
                row['loss_balance'] = config.get('loss_balance', 'N/A')
                row['domain_adv'] = config.get('domain_adv', 'N/A')
                row['demographics'] = config.get('demographics', 'N/A')

            rows.append(row)

        df = pd.DataFrame(rows)

        # Save CSV
        summary_file = self.results_dir / 'summary.csv'
        df.to_csv(summary_file, index=False)
        print(f"✅ Saved summary CSV: {summary_file}")

        # Filter successful experiments
        df_success = df[df['success'] == True].copy()

        if len(df_success) == 0:
            print("\n❌ No successful experiments to analyze!")
            return

        # Sort by NRMSE
        df_sorted = df_success.sort_values('test_nrmse')

        # Generate text report
        report_file = self.results_dir / 'summary_report.txt'
        with open(report_file, 'w') as f:
            f.write("="*80 + "\n")
            f.write("ABLATION STUDY - FINAL REPORT\n")
            f.write("="*80 + "\n\n")

            f.write(f"Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total experiments: {len(self.experiments)}\n")
            f.write(f"Successful: {len(df_success)}\n")
            f.write(f"Failed: {len(df) - len(df_success)}\n\n")

            f.write("="*80 + "\n")
            f.write("TOP 10 CONFIGURATIONS\n")
            f.write("="*80 + "\n\n")

            for rank, (_, row) in enumerate(df_sorted.head(10).iterrows(), 1):
                f.write(f"{rank}. {row['experiment']}\n")
                f.write(f"   Test NRMSE: {row['test_nrmse']:.6f}\n")
                f.write(f"   Val NRMSE:  {row['val_nrmse']:.6f}\n")
                f.write(f"   Best Epoch: {row['best_epoch']}\n")
                f.write(f"   Duration:   {row['duration_min']:.1f} min\n")
                f.write(f"   Config:\n")
                f.write(f"     - Augmentation:  {row.get('augmentation', 'N/A')}\n")
                f.write(f"     - Loss Balance:  {row.get('loss_balance', 'N/A')}\n")
                f.write(f"     - Domain Adv:    {row.get('domain_adv', 'N/A')}\n")
                f.write(f"     - Demographics:  {row.get('demographics', 'N/A')}\n")
                f.write("\n")

            # Best configuration
            best = df_sorted.iloc[0]
            f.write("="*80 + "\n")
            f.write("🏆 BEST CONFIGURATION\n")
            f.write("="*80 + "\n\n")
            f.write(f"Experiment: {best['experiment']}\n")
            f.write(f"Test NRMSE: {best['test_nrmse']:.6f}\n")
            f.write(f"Val NRMSE:  {best['val_nrmse']:.6f}\n\n")
            f.write("Configuration:\n")
            f.write(f"  --augmentation {best.get('augmentation', 'none')}\n")
            f.write(f"  --loss_balance {best.get('loss_balance', 'equal')}\n")
            f.write(f"  --domain_adv {best.get('domain_adv', 'disabled')}\n")
            f.write(f"  --demographics {best.get('demographics', 'disabled')}\n\n")

            # Improvement over baseline
            baseline = df_success[df_success['experiment'].str.contains('baseline')].copy()
            if len(baseline) > 0:
                baseline_nrmse = baseline.iloc[0]['test_nrmse']
                improvement = baseline_nrmse - best['test_nrmse']
                pct_improvement = (improvement / baseline_nrmse) * 100

                f.write(f"Baseline NRMSE: {baseline_nrmse:.6f}\n")
                f.write(f"Improvement: {improvement:.6f} ({pct_improvement:.1f}% better)\n\n")

            f.write("="*80 + "\n")

        print(f"✅ Saved detailed report: {report_file}")

        # Print summary to console
        print("\n" + "="*80)
        print("🏆 TOP 5 CONFIGURATIONS")
        print("="*80 + "\n")

        for rank, (_, row) in enumerate(df_sorted.head(5).iterrows(), 1):
            print(f"{rank}. {row['experiment']}")
            print(f"   NRMSE: {row['test_nrmse']:.6f}")
            print(f"   Config: aug={row.get('augmentation', 'N/A')}, "
                  f"loss={row.get('loss_balance', 'N/A')}, "
                  f"domain={row.get('domain_adv', 'N/A')}, "
                  f"demo={row.get('demographics', 'N/A')}")
            print()

        # Best configuration
        best = df_sorted.iloc[0]
        print("="*80)
        print(f"🎯 RECOMMENDED FOR FINAL TRAINING: {best['experiment']}")
        print(f"   Test NRMSE: {best['test_nrmse']:.6f}")
        print("="*80 + "\n")

        # Final sync
        if self.drive_sync:
            self._sync_to_drive()


def create_colab_quick_ablation():
    """
    Quick ablation for Colab (tests key configurations).

    ~6-12 hours total on T4 GPU.
    """
    base_cmd = (
        "python EEGMamba/train_challenge1_multi_release.py "
        "--data_dir data "
        "--mini True "
        "--batch_size 128 "
        "--epochs 20 "  # Moderate epochs for quick test
        "--lr 1e-3 "
        "--cuda 0 "
        "--augmentation {augmentation} "
        "--experiment_name {name} "
        "--save_dir ablation_results/{name}"
    )

    experiments = [
        # Baseline
        {'name': 'baseline', 'augmentation': 'none'},

        # Individual augmentations
        {'name': 'aug_light', 'augmentation': 'light'},
        {'name': 'aug_medium', 'augmentation': 'medium'},
        {'name': 'aug_heavy', 'augmentation': 'heavy'},
        {'name': 'aug_recommended', 'augmentation': 'recommended'},
    ]

    return base_cmd, experiments


def create_colab_comprehensive_ablation():
    """
    Comprehensive ablation for Colab/GCP (tests all configurations).

    ~2-4 days total on T4/V100 GPU.
    """
    base_cmd = (
        "python EEGMamba/train_challenge1_multi_release.py "
        "--data_dir data "
        "--mini True "
        "--batch_size 128 "
        "--epochs 50 "  # Good balance of time vs performance
        "--lr 1e-3 "
        "--cuda 0 "
        "--augmentation {augmentation} "
        "--experiment_name {name} "
        "--save_dir ablation_results/{name}"
    )

    experiments = []

    # Baseline
    experiments.append({'name': 'baseline', 'augmentation': 'none'})

    # All augmentation levels
    for aug in ['light', 'medium', 'heavy', 'recommended']:
        experiments.append({
            'name': f'aug_{aug}',
            'augmentation': aug
        })

    # Note: When other improvements are integrated, add them here
    # Example:
    # for aug in ['none', 'recommended']:
    #     for loss in ['equal', 'uncertainty']:
    #         for domain in ['disabled', 'recommended']:
    #             experiments.append({
    #                 'name': f'aug_{aug}_loss_{loss}_domain_{domain}',
    #                 'augmentation': aug,
    #                 'loss_balance': loss,
    #                 'domain_adv': domain
    #             })

    return base_cmd, experiments


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='Run automated ablation in Colab')
    parser.add_argument('--mode', type=str, choices=['quick', 'comprehensive'],
                        default='quick',
                        help='Ablation mode: quick (5 configs, ~6-12h) or comprehensive (20+ configs, 2-4 days)')
    parser.add_argument('--challenge', type=str, choices=['1', '2'],
                        default='1', help='Which challenge')
    parser.add_argument('--drive-sync', action='store_true',
                        help='Enable Google Drive sync')

    args = parser.parse_args()

    # Create experiment configuration
    if args.mode == 'quick':
        base_cmd, experiments = create_colab_quick_ablation()
        print(f"🚀 Quick ablation mode: {len(experiments)} experiments")
    else:
        base_cmd, experiments = create_colab_comprehensive_ablation()
        print(f"🚀 Comprehensive ablation mode: {len(experiments)} experiments")

    # Adjust for Challenge 2
    if args.challenge == '2':
        base_cmd = base_cmd.replace('challenge1', 'challenge2')
        base_cmd = base_cmd.replace('--epochs 20', '--epochs 10')  # Faster for C2
        base_cmd = base_cmd.replace('--epochs 50', '--epochs 25')
        experiments = [{**e, 'name': e['name'].replace('aug_', 'c2_aug_')} for e in experiments]

    # Create and run ablation
    runner = ColabAblationRunner(
        base_command=base_cmd,
        experiments=experiments,
        results_dir=f'ablation_results_c{args.challenge}_{args.mode}',
        drive_sync=args.drive_sync
    )

    # Run all experiments
    results = runner.run_all()

    print(f"\n✅ Ablation study complete!")
    print(f"   Total experiments: {len(results)}")
    print(f"   Results: {runner.results_dir}/summary_report.txt")
