"""
Final validation script to ensure everything is ready for Colab training.
Run this before uploading to Colab to catch any issues.
"""

import os
import sys
from pathlib import Path

def check_file(filepath, description):
    """Check if a file exists."""
    if Path(filepath).exists():
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ MISSING {description}: {filepath}")
        return False

def check_directory(dirpath, description):
    """Check if a directory exists."""
    if Path(dirpath).exists() and Path(dirpath).is_dir():
        file_count = len(list(Path(dirpath).rglob('*')))
        print(f"✅ {description}: {dirpath} ({file_count} files)")
        return True
    else:
        print(f"❌ MISSING {description}: {dirpath}")
        return False

def check_content(filepath, search_strings, description):
    """Check if file contains specific strings."""
    try:
        with open(filepath, 'r') as f:
            content = f.read()

        all_found = True
        for search_str in search_strings:
            if search_str in content:
                print(f"  ✅ Contains: {search_str}")
            else:
                print(f"  ❌ Missing: {search_str}")
                all_found = False

        if all_found:
            print(f"✅ {description}")
        else:
            print(f"⚠️ {description} - some checks failed")

        return all_found
    except Exception as e:
        print(f"❌ Error checking {description}: {e}")
        return False

def main():
    print("="*80)
    print("VALIDATION: EEG Foundation Challenge - Phase 1 Setup")
    print("="*80)
    print()

    all_checks_passed = True

    # 1. Check essential training scripts
    print("\n📝 TRAINING SCRIPTS")
    print("-" * 80)
    all_checks_passed &= check_file(
        "EEGMamba/train_challenge1_multi_release.py",
        "Challenge 1 multi-release training"
    )
    all_checks_passed &= check_file(
        "EEGMamba/train_challenge2_multi_release.py",
        "Challenge 2 multi-task training"
    )

    # 2. Check inference scripts
    print("\n🔮 INFERENCE SCRIPTS")
    print("-" * 80)
    all_checks_passed &= check_file(
        "EEGMamba/predict_challenge1.py",
        "Challenge 1 prediction"
    )
    all_checks_passed &= check_file(
        "EEGMamba/predict_challenge2.py",
        "Challenge 2 prediction"
    )

    # 3. Check preprocessing
    print("\n⚙️ PREPROCESSING")
    print("-" * 80)
    all_checks_passed &= check_file(
        "EEGMamba/preprocessing/preprocessing_hbn.py",
        "HBN preprocessing (updated)"
    )

    # Check for multi-release functions
    print("\nChecking preprocessing functions...")
    all_checks_passed &= check_content(
        "EEGMamba/preprocessing/preprocessing_hbn.py",
        [
            "load_hbn_for_challenge1_multi_release",
            "load_hbn_for_challenge2_multi_task"
        ],
        "Multi-release functions present"
    )

    # 4. Check models
    print("\n🧠 MODELS")
    print("-" * 80)
    all_checks_passed &= check_file(
        "EEGMamba/models/model_for_challenge1.py",
        "Challenge 1 model"
    )
    all_checks_passed &= check_file(
        "EEGMamba/models/model_for_challenge2.py",
        "Challenge 2 model"
    )
    all_checks_passed &= check_file(
        "EEGMamba/models/eegmamba_hbn.py",
        "EEGMamba backbone"
    )
    all_checks_passed &= check_directory(
        "EEGMamba/modules",
        "Mamba modules directory"
    )

    # Check for MSELoss in Challenge 2 model
    print("\nChecking Challenge 2 model uses MSELoss...")
    all_checks_passed &= check_content(
        "EEGMamba/models/model_for_challenge2.py",
        ["nn.MSELoss()"],
        "Challenge 2 uses MSELoss (not L1Loss)"
    )

    # 5. Check training scripts use NRMSE
    print("\n📊 METRICS VALIDATION")
    print("-" * 80)

    print("Checking Challenge 1 training uses NRMSE...")
    all_checks_passed &= check_content(
        "EEGMamba/train_challenge1_multi_release.py",
        ["nrmse", "target_std", "MSELoss"],
        "Challenge 1 NRMSE implementation"
    )

    print("\nChecking Challenge 2 training uses NRMSE...")
    all_checks_passed &= check_content(
        "EEGMamba/train_challenge2_multi_release.py",
        ["nrmse", "target_std", "MSELoss"],
        "Challenge 2 NRMSE implementation"
    )

    # 6. Check documentation
    print("\n📚 DOCUMENTATION")
    print("-" * 80)
    all_checks_passed &= check_file(
        "HYBRID_STRATEGY_PLAN.md",
        "Strategy plan"
    )
    all_checks_passed &= check_file(
        "READY_FOR_COLAB_TRAINING.md",
        "Colab guide"
    )
    all_checks_passed &= check_file(
        "FINAL_CHECKLIST.md",
        "Checklist"
    )
    all_checks_passed &= check_file(
        "COMPLETE_PROJECT_SUMMARY.md",
        "Project summary"
    )

    # 7. Check Colab notebook
    print("\n📓 COLAB NOTEBOOK")
    print("-" * 80)
    all_checks_passed &= check_file(
        "EEGMultiTask_Phase1_Training.ipynb",
        "Training notebook"
    )

    # 8. Check requirements
    print("\n📦 REQUIREMENTS")
    print("-" * 80)
    all_checks_passed &= check_file(
        "requirements_submission.txt",
        "Package requirements"
    )

    # 9. Summary
    print("\n" + "="*80)
    print("VALIDATION SUMMARY")
    print("="*80)

    if all_checks_passed:
        print("✅ ALL CHECKS PASSED!")
        print("\n🎉 You're ready for Colab training!")
        print("\nNext steps:")
        print("  1. Upload EEGMamba/ folder to Google Drive")
        print("  2. Open EEGMultiTask_Phase1_Training.ipynb in Colab")
        print("  3. Change runtime to GPU")
        print("  4. Run all cells")
        print("\nExpected training time: 24-36 hours total")
        return 0
    else:
        print("❌ SOME CHECKS FAILED")
        print("\nPlease fix the issues above before proceeding.")
        print("See documentation for details:")
        print("  - READY_FOR_COLAB_TRAINING.md")
        print("  - COMPLETE_PROJECT_SUMMARY.md")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
