"""Quick 10-epoch test for Challenge 1 validation."""
import sys
import argparse
sys.path.append('EEGMamba')

from EEGMamba.train_challenge1 import *

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Quick Challenge 1 Test')

    # Data parameters
    parser.add_argument('--data_dir', type=str, default='data',
                        help='Path to data directory')
    parser.add_argument('--release', type=str, default='R5',
                        help='Release name (R5, R1, etc.)')
    parser.add_argument('--mini', type=bool, default=True,
                        help='Use mini release')

    # Training parameters
    parser.add_argument('--batch_size', type=int, default=128)
    parser.add_argument('--epochs', type=int, default=10,
                        help='Number of epochs for quick test')
    parser.add_argument('--lr', type=float, default=1e-3)
    parser.add_argument('--cuda', type=int, default=0,
                        help='CUDA device ID')

    # Model parameters
    parser.add_argument('--n_layer', type=int, default=12)
    parser.add_argument('--use_pretrained', type=bool, default=False)

    # Save parameters
    parser.add_argument('--save_dir', type=str, default='checkpoints/challenge1_test',
                        help='Directory to save test results')

    args = parser.parse_args()

    print("="*60)
    print("QUICK TEST: Challenge 1 (10 epochs)")
    print("="*60)
    print(f"Release: {args.release} (mini={args.mini})")
    print(f"Epochs: {args.epochs}")
    print(f"Batch size: {args.batch_size}")
    print(f"Learning rate: {args.lr}")
    print("="*60)

    # Run training with the parameters
    # Note: This assumes train_challenge1.py has a main training function
    # You may need to adjust based on the actual structure

    import subprocess
    cmd = [
        'python', 'EEGMamba/train_challenge1.py',
        '--data_dir', args.data_dir,
        '--release', args.release,
        '--mini', str(args.mini),
        '--batch_size', str(args.batch_size),
        '--epochs', str(args.epochs),
        '--lr', str(args.lr),
        '--cuda', str(args.cuda),
        '--n_layer', str(args.n_layer),
        '--use_pretrained', str(args.use_pretrained),
        '--save_dir', args.save_dir
    ]

    result = subprocess.run(cmd)

    if result.returncode == 0:
        print("\n" + "="*60)
        print("✅ QUICK TEST PASSED!")
        print("="*60)
        print("\nNext steps:")
        print("1. Check results in:", args.save_dir)
        print("2. If RMSE < 0.6, proceed to full training")
        print("3. If errors, debug before continuing")
    else:
        print("\n" + "="*60)
        print("❌ QUICK TEST FAILED")
        print("="*60)
        print("Check error messages above and debug")
        sys.exit(1)
