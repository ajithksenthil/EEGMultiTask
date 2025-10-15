@echo off
REM Setup script for EEGMamba Competition Environment (Windows)

echo ================================================
echo EEGMamba Competition Environment Setup
echo ================================================

REM Check Python version
echo.
echo Checking Python version...
python --version
if %errorlevel% neq 0 (
    echo Error: Python not found. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

REM Create virtual environment
echo.
echo Creating virtual environment...
python -m venv venv
if %errorlevel% neq 0 (
    echo Error: Failed to create virtual environment.
    pause
    exit /b 1
)
echo Virtual environment created

REM Activate virtual environment
echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo Error: Failed to activate virtual environment.
    pause
    exit /b 1
)
echo Virtual environment activated

REM Upgrade pip
echo.
echo Upgrading pip...
python -m pip install --upgrade pip setuptools wheel

REM Install PyTorch
echo.
echo Installing PyTorch...
echo Note: This installs CPU version. For CUDA, see: https://pytorch.org/get-started/locally/
pip install torch torchvision torchaudio

REM For CUDA 11.8, use this instead:
REM pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

REM For CUDA 12.1, use this instead:
REM pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

echo PyTorch installed

REM Install Mamba
echo.
echo Installing Mamba...
echo Note: This may take a few minutes
pip install mamba-ssm causal-conv1d
if %errorlevel% neq 0 (
    echo Warning: Failed to install mamba-ssm. You may need to install Visual Studio Build Tools.
    echo Download from: https://visualstudio.microsoft.com/downloads/
)

REM Install remaining requirements
echo.
echo Installing remaining requirements...
pip install -r requirements.txt

REM Install EEGMamba requirements
echo.
echo Installing EEGMamba-specific requirements...
if exist "EEGMamba\requirements.txt" (
    pip install -r EEGMamba\requirements.txt
)

REM Verify installation
echo.
echo ================================================
echo Verifying installation...
echo ================================================

python -c "import sys; print(f'Python version: {sys.version}')"

python -c "packages = ['torch', 'numpy', 'pandas', 'sklearn', 'mne', 'braindecode', 'eegdash', 'einops']; failed = []; [print(f'✓ {p}') if __import__(p) else failed.append(p) for p in packages]; print(f'\n✓ All required packages installed!') if not failed else print(f'\n⚠ Warning: {len(failed)} packages failed')"

echo.
echo ================================================
echo Setup Complete!
echo ================================================
echo.
echo To activate the environment in the future, run:
echo   venv\Scripts\activate.bat
echo.
echo To deactivate, run:
echo   deactivate
echo.
echo Next steps:
echo   1. Download HBN-EEG data
echo   2. Run: python train_challenge1.py --mini True
echo ================================================

pause
