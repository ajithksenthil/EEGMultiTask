"""
Verification script to check if all required packages are installed correctly.
Run this after setting up your environment.
"""

import sys
from importlib import import_module

def check_package(package_name, display_name=None):
    """Check if a package can be imported."""
    if display_name is None:
        display_name = package_name

    try:
        module = import_module(package_name)
        version = getattr(module, '__version__', 'unknown')
        print(f"✓ {display_name:25s} (version: {version})")
        return True
    except ImportError as e:
        print(f"✗ {display_name:25s} - NOT FOUND")
        print(f"  Error: {e}")
        return False
    except Exception as e:
        print(f"⚠ {display_name:25s} - WARNING: {e}")
        return True

def main():
    print("="*70)
    print("EEGMamba Competition - Installation Verification")
    print("="*70)
    print()

    # Check Python version
    print(f"Python version: {sys.version}")
    print()

    # Critical packages (must have)
    print("Critical Packages:")
    print("-"*70)
    critical = {
        'torch': 'PyTorch',
        'numpy': 'NumPy',
        'pandas': 'Pandas',
        'sklearn': 'Scikit-learn',
        'mne': 'MNE-Python',
        'braindecode': 'Braindecode',
        'eegdash': 'EEGDash',
        'einops': 'Einops',
    }

    critical_results = {}
    for pkg, name in critical.items():
        critical_results[pkg] = check_package(pkg, name)

    # Important packages (needed for full functionality)
    print()
    print("Important Packages:")
    print("-"*70)
    important = {
        'scipy': 'SciPy',
        'joblib': 'Joblib',
        'tqdm': 'TQDM',
        'matplotlib': 'Matplotlib',
    }

    important_results = {}
    for pkg, name in important.items():
        important_results[pkg] = check_package(pkg, name)

    # Optional packages (nice to have)
    print()
    print("Optional Packages:")
    print("-"*70)
    optional = {
        'mamba_ssm': 'Mamba SSM',
        'causal_conv1d': 'Causal Conv1D',
        'rotary_embedding_torch': 'Rotary Embeddings',
        'lightning': 'PyTorch Lightning',
    }

    optional_results = {}
    for pkg, name in optional.items():
        optional_results[pkg] = check_package(pkg, name)

    # Test PyTorch CUDA
    print()
    print("PyTorch Configuration:")
    print("-"*70)
    try:
        import torch
        print(f"PyTorch version: {torch.__version__}")
        print(f"CUDA available: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"CUDA version: {torch.version.cuda}")
            print(f"Number of GPUs: {torch.cuda.device_count()}")
            print(f"Current device: {torch.cuda.current_device()}")
            print(f"Device name: {torch.cuda.get_device_name(0)}")
        else:
            print("Running on CPU (no GPU detected)")
    except Exception as e:
        print(f"Error checking PyTorch: {e}")

    # Test critical imports for the project
    print()
    print("Project-Specific Imports:")
    print("-"*70)

    project_imports = [
        ('torch.nn', 'PyTorch Neural Networks'),
        ('torch.optim', 'PyTorch Optimizers'),
        ('mne.io', 'MNE IO'),
        ('braindecode.models', 'Braindecode Models'),
        ('braindecode.datasets', 'Braindecode Datasets'),
        ('eegdash.dataset', 'EEGDash Dataset'),
    ]

    project_results = {}
    for pkg, name in project_imports:
        project_results[pkg] = check_package(pkg, name)

    # Summary
    print()
    print("="*70)
    print("Summary:")
    print("="*70)

    critical_passed = sum(critical_results.values())
    critical_total = len(critical_results)

    important_passed = sum(important_results.values())
    important_total = len(important_results)

    optional_passed = sum(optional_results.values())
    optional_total = len(optional_results)

    project_passed = sum(project_results.values())
    project_total = len(project_results)

    print(f"Critical packages:  {critical_passed}/{critical_total} installed")
    print(f"Important packages: {important_passed}/{important_total} installed")
    print(f"Optional packages:  {optional_passed}/{optional_total} installed")
    print(f"Project imports:    {project_passed}/{project_total} working")

    print()

    if critical_passed == critical_total and project_passed == project_total:
        print("✓ ALL CRITICAL PACKAGES INSTALLED!")
        print()
        print("You can now run:")
        print("  python train_challenge1.py --mini True")
        print("  python train_challenge2.py --mini True")
        return 0
    else:
        print("✗ SOME CRITICAL PACKAGES ARE MISSING!")
        print()
        print("Missing packages:")
        for pkg, installed in critical_results.items():
            if not installed:
                print(f"  - {pkg}")
        for pkg, installed in project_results.items():
            if not installed:
                print(f"  - {pkg}")

        print()
        print("Please install missing packages:")
        print("  pip install <package-name>")
        print()
        print("Or try:")
        print("  pip install -r requirements.txt")
        return 1

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nVerification interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
