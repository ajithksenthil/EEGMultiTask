#!/bin/bash
# Setup script for EEGMamba Competition Environment

echo "================================================"
echo "EEGMamba Competition Environment Setup"
echo "================================================"

# Check Python version
echo ""
echo "Checking Python version..."
python3 --version

if [ $? -ne 0 ]; then
    echo "Error: Python3 not found. Please install Python 3.8 or higher."
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

if [ $? -ne 0 ]; then
    echo "Error: Failed to create virtual environment."
    exit 1
fi

echo "✓ Virtual environment created"

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

if [ $? -ne 0 ]; then
    echo "Error: Failed to activate virtual environment."
    exit 1
fi

echo "✓ Virtual environment activated"

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Install PyTorch (CPU version - change if you need CUDA)
echo ""
echo "Installing PyTorch..."
echo "Note: This installs CPU version. For CUDA, see: https://pytorch.org/get-started/locally/"
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# For CUDA 11.8, uncomment this instead:
# pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# For CUDA 12.1, uncomment this instead:
# pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

echo "✓ PyTorch installed"

# Install Mamba (may require compilation)
echo ""
echo "Installing Mamba..."
echo "Note: This may take a few minutes and requires a C++ compiler"
pip install mamba-ssm causal-conv1d

if [ $? -ne 0 ]; then
    echo "Warning: Failed to install mamba-ssm. You may need to install build tools."
    echo "On Ubuntu/Debian: sudo apt-get install build-essential"
    echo "On macOS: xcode-select --install"
fi

# Install remaining requirements
echo ""
echo "Installing remaining requirements..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "Warning: Some packages failed to install. Check the output above."
fi

# Install EEGMamba requirements
echo ""
echo "Installing EEGMamba-specific requirements..."
if [ -f "EEGMamba/requirements.txt" ]; then
    pip install -r EEGMamba/requirements.txt
fi

# Verify installation
echo ""
echo "================================================"
echo "Verifying installation..."
echo "================================================"

python3 << END
import sys
print(f"Python version: {sys.version}")

# Test critical imports
packages = [
    'torch',
    'numpy',
    'pandas',
    'sklearn',
    'mne',
    'braindecode',
    'eegdash',
    'einops',
]

failed = []
for package in packages:
    try:
        __import__(package)
        print(f"✓ {package}")
    except ImportError:
        print(f"✗ {package} - FAILED")
        failed.append(package)

# Test optional imports
print("\nOptional packages:")
optional = ['mamba_ssm', 'causal_conv1d', 'lightning']
for package in optional:
    try:
        __import__(package)
        print(f"✓ {package}")
    except ImportError:
        print(f"✗ {package} - not installed (optional)")

if failed:
    print(f"\n⚠ Warning: {len(failed)} required packages failed to import:")
    for pkg in failed:
        print(f"  - {pkg}")
    sys.exit(1)
else:
    print("\n✓ All required packages installed successfully!")
END

if [ $? -eq 0 ]; then
    echo ""
    echo "================================================"
    echo "✓ Setup Complete!"
    echo "================================================"
    echo ""
    echo "To activate the environment in the future, run:"
    echo "  source venv/bin/activate"
    echo ""
    echo "To deactivate, run:"
    echo "  deactivate"
    echo ""
    echo "Next steps:"
    echo "  1. Download HBN-EEG data"
    echo "  2. Run: python train_challenge1.py --mini True"
    echo "================================================"
else
    echo ""
    echo "⚠ Setup completed with warnings. Check the output above."
fi
