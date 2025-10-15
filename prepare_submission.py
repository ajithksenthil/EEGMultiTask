"""
Script to prepare submission zip for EEG Foundation Challenge.

Creates a zip file with:
- submission.py
- weights_challenge_1.pt
- weights_challenge_2.pt
- models/ directory with necessary code
"""

import zipfile
import shutil
from pathlib import Path


def prepare_submission(
    output_zip="submission-to-upload.zip",
    weights_dir="EEGMamba/checkpoints",
    models_dir="EEGMamba/models",
    modules_dir="EEGMamba/modules"
):
    """
    Prepare submission zip file.

    Args:
        output_zip: Name of output zip file
        weights_dir: Directory containing trained weights
        models_dir: Directory containing model code
        modules_dir: Directory containing Mamba modules
    """
    print("Preparing submission for EEG Foundation Challenge...")

    # Check required files exist
    submission_py = Path("submission.py")
    if not submission_py.exists():
        raise FileNotFoundError("submission.py not found!")

    weights_c1 = Path(weights_dir) / "challenge1" / "weights_challenge_1.pt"
    weights_c2 = Path(weights_dir) / "challenge2" / "weights_challenge_2.pt"

    if not weights_c1.exists():
        print(f"Warning: {weights_c1} not found!")
        print("Training Challenge 1 model first...")

    if not weights_c2.exists():
        print(f"Warning: {weights_c2} not found!")
        print("Training Challenge 2 model first...")

    # Create temporary directory structure
    temp_dir = Path("submission_temp")
    temp_dir.mkdir(exist_ok=True)

    try:
        print("\n1. Copying submission.py...")
        shutil.copy(submission_py, temp_dir / "submission.py")

        print("2. Copying weights...")
        if weights_c1.exists():
            shutil.copy(weights_c1, temp_dir / "weights_challenge_1.pt")
            print(f"   ✓ weights_challenge_1.pt ({weights_c1.stat().st_size / 1e6:.1f} MB)")
        else:
            print("   ✗ weights_challenge_1.pt missing")

        if weights_c2.exists():
            shutil.copy(weights_c2, temp_dir / "weights_challenge_2.pt")
            print(f"   ✓ weights_challenge_2.pt ({weights_c2.stat().st_size / 1e6:.1f} MB)")
        else:
            print("   ✗ weights_challenge_2.pt missing")

        print("3. Copying model code...")
        models_dest = temp_dir / "models"
        models_dest.mkdir(exist_ok=True)

        # Copy model files
        model_files = [
            "eegmamba_hbn.py",
            "model_for_challenge1.py",
            "model_for_challenge2.py",
        ]

        for model_file in model_files:
            src = Path(models_dir) / model_file
            if src.exists():
                shutil.copy(src, models_dest / model_file)
                print(f"   ✓ {model_file}")
            else:
                print(f"   ✗ {model_file} missing")

        print("4. Copying Mamba modules...")
        modules_dest = temp_dir / "modules"
        modules_dest.mkdir(exist_ok=True)

        module_files = [
            "__init__.py",
            "config_mamba.py",
            "mixer_seq_simple.py",
        ]

        for module_file in module_files:
            src = Path(modules_dir) / module_file
            if src.exists():
                shutil.copy(src, modules_dest / module_file)
                print(f"   ✓ {module_file}")
            else:
                print(f"   ✗ {module_file} missing")

        print("\n5. Creating zip file...")
        with zipfile.ZipFile(output_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file in temp_dir.rglob('*'):
                if file.is_file():
                    arcname = file.relative_to(temp_dir)
                    zipf.write(file, arcname)
                    print(f"   Added: {arcname}")

        print(f"\n✓ Submission created: {output_zip}")
        print(f"  Size: {Path(output_zip).stat().st_size / 1e6:.1f} MB")

        # Verify zip contents
        print("\n6. Verifying zip contents...")
        with zipfile.ZipFile(output_zip, 'r') as zipf:
            files = zipf.namelist()
            print(f"   Total files: {len(files)}")
            for f in sorted(files):
                print(f"   - {f}")

        # Check required files
        required = [
            "submission.py",
            "weights_challenge_1.pt",
            "weights_challenge_2.pt"
        ]

        missing = [f for f in required if f not in files]
        if missing:
            print(f"\n⚠ Warning: Missing required files: {missing}")
        else:
            print("\n✓ All required files present!")

    finally:
        # Clean up temp directory
        print("\n7. Cleaning up...")
        shutil.rmtree(temp_dir)
        print("   ✓ Temporary files removed")

    print("\n" + "="*60)
    print("Submission preparation complete!")
    print(f"Upload '{output_zip}' to the competition platform.")
    print("="*60)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Prepare competition submission")
    parser.add_argument('--output', type=str, default='submission-to-upload.zip',
                        help='Output zip file name')
    parser.add_argument('--weights_dir', type=str, default='EEGMamba/checkpoints',
                        help='Directory containing trained weights')
    parser.add_argument('--models_dir', type=str, default='EEGMamba/models',
                        help='Directory containing model code')
    parser.add_argument('--modules_dir', type=str, default='EEGMamba/modules',
                        help='Directory containing Mamba modules')

    args = parser.parse_args()

    prepare_submission(
        output_zip=args.output,
        weights_dir=args.weights_dir,
        models_dir=args.models_dir,
        modules_dir=args.modules_dir
    )
