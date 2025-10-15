#!/bin/bash

################################################################################
# Production Readiness Verification Script
#
# Verifies that everything is ready for competition with no placeholders
################################################################################

set -e

echo "========================================="
echo "🔍 Production Readiness Check"
echo "========================================="
echo ""

ERRORS=0
WARNINGS=0

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check 1: Required files exist
echo "📁 Checking required files..."

REQUIRED_FILES=(
    "run_ablation_study.py"
    "colab_ablation_runner.py"
    "gcp_setup_and_run.sh"
    "gcp_cleanup.sh"
    "EEG_Ablation_Colab.ipynb"
    "QUICK_START_CHECKLIST.md"
    "AUTOMATED_WINNING_STRATEGY.md"
    "IMPROVEMENTS_GUIDE.md"
    "PRODUCTION_READY_STATUS.md"
    "EEGMamba/train_challenge1_multi_release.py"
    "EEGMamba/train_challenge2_multi_release.py"
    "EEGMamba/augmentation/eeg_augmentations.py"
    "EEGMamba/improvements/loss_balancing.py"
    "EEGMamba/improvements/domain_adversarial.py"
    "EEGMamba/improvements/demographic_features.py"
)

for file in "${REQUIRED_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo -e "  ${GREEN}✓${NC} $file"
    else
        echo -e "  ${RED}✗${NC} $file (MISSING)"
        ERRORS=$((ERRORS + 1))
    fi
done

echo ""

# Check 2: No placeholders in critical files
echo "🔎 Checking for placeholders..."

PLACEHOLDER_PATTERNS=(
    "YOUR_USERNAME"
    "YOUR_DRIVE_FOLDER_ID"
    "CHANGE_THIS"
    "FIX_ME"
    "PLACEHOLDER"
)

CRITICAL_FILES=(
    "gcp_setup_and_run.sh"
    "colab_ablation_runner.py"
)

FOUND_PLACEHOLDERS=0

for file in "${CRITICAL_FILES[@]}"; do
    if [ -f "$file" ]; then
        for pattern in "${PLACEHOLDER_PATTERNS[@]}"; do
            # Check for uncommented placeholders
            if grep -q "^[^#]*$pattern" "$file" 2>/dev/null; then
                echo -e "  ${RED}✗${NC} Found '$pattern' in $file"
                FOUND_PLACEHOLDERS=$((FOUND_PLACEHOLDERS + 1))
                ERRORS=$((ERRORS + 1))
            fi
        done
    fi
done

if [ $FOUND_PLACEHOLDERS -eq 0 ]; then
    echo -e "  ${GREEN}✓${NC} No placeholders in critical files"
fi

echo ""

# Check 3: Python syntax
echo "🐍 Checking Python syntax..."

PYTHON_FILES=(
    "run_ablation_study.py"
    "colab_ablation_runner.py"
    "EEGMamba/train_challenge1_multi_release.py"
    "EEGMamba/train_challenge2_multi_release.py"
    "EEGMamba/augmentation/eeg_augmentations.py"
)

for file in "${PYTHON_FILES[@]}"; do
    if [ -f "$file" ]; then
        if python3 -m py_compile "$file" 2>/dev/null; then
            echo -e "  ${GREEN}✓${NC} $file"
        else
            echo -e "  ${RED}✗${NC} $file (SYNTAX ERROR)"
            ERRORS=$((ERRORS + 1))
        fi
    fi
done

echo ""

# Check 4: Augmentation integration
echo "🔧 Checking augmentation integration..."

if grep -q "from augmentation.augmented_dataset import" "EEGMamba/train_challenge1_multi_release.py"; then
    echo -e "  ${GREEN}✓${NC} Challenge 1 has augmentation import"
else
    echo -e "  ${RED}✗${NC} Challenge 1 missing augmentation import"
    ERRORS=$((ERRORS + 1))
fi

if grep -q "from augmentation.augmented_dataset import" "EEGMamba/train_challenge2_multi_release.py"; then
    echo -e "  ${GREEN}✓${NC} Challenge 2 has augmentation import"
else
    echo -e "  ${RED}✗${NC} Challenge 2 missing augmentation import"
    ERRORS=$((ERRORS + 1))
fi

if grep -q "wrap_datasets_with_augmentation" "EEGMamba/train_challenge1_multi_release.py"; then
    echo -e "  ${GREEN}✓${NC} Challenge 1 uses augmentation wrapper"
else
    echo -e "  ${RED}✗${NC} Challenge 1 missing augmentation wrapper"
    ERRORS=$((ERRORS + 1))
fi

if grep -q "wrap_datasets_with_augmentation" "EEGMamba/train_challenge2_multi_release.py"; then
    echo -e "  ${GREEN}✓${NC} Challenge 2 uses augmentation wrapper"
else
    echo -e "  ${RED}✗${NC} Challenge 2 missing augmentation wrapper"
    ERRORS=$((ERRORS + 1))
fi

echo ""

# Check 5: Improvement code complete
echo "💡 Checking improvements implementation..."

IMPROVEMENT_FILES=(
    "EEGMamba/improvements/loss_balancing.py"
    "EEGMamba/improvements/domain_adversarial.py"
    "EEGMamba/improvements/demographic_features.py"
    "EEGMamba/improvements/__init__.py"
)

for file in "${IMPROVEMENT_FILES[@]}"; do
    if [ -f "$file" ]; then
        if [ -s "$file" ]; then
            echo -e "  ${GREEN}✓${NC} $file (present and non-empty)"
        else
            echo -e "  ${YELLOW}⚠${NC} $file (empty file)"
            WARNINGS=$((WARNINGS + 1))
        fi
    else
        echo -e "  ${RED}✗${NC} $file (missing)"
        ERRORS=$((ERRORS + 1))
    fi
done

echo ""

# Check 6: Documentation complete
echo "📚 Checking documentation..."

DOC_FILES=(
    "QUICK_START_CHECKLIST.md"
    "AUTOMATED_WINNING_STRATEGY.md"
    "IMPROVEMENTS_GUIDE.md"
    "PRODUCTION_READY_STATUS.md"
    "ABLATION_STUDY_GUIDE.md"
)

for file in "${DOC_FILES[@]}"; do
    if [ -f "$file" ] && [ -s "$file" ]; then
        echo -e "  ${GREEN}✓${NC} $file"
    else
        echo -e "  ${YELLOW}⚠${NC} $file (missing or empty)"
        WARNINGS=$((WARNINGS + 1))
    fi
done

echo ""

# Summary
echo "========================================="
echo "📊 VERIFICATION SUMMARY"
echo "========================================="

if [ $ERRORS -eq 0 ] && [ $WARNINGS -eq 0 ]; then
    echo -e "${GREEN}✅ ALL CHECKS PASSED${NC}"
    echo ""
    echo "🎉 PRODUCTION READY!"
    echo ""
    echo "Next steps:"
    echo "  1. Read QUICK_START_CHECKLIST.md"
    echo "  2. Upload to Google Drive"
    echo "  3. Open EEG_Ablation_Colab.ipynb"
    echo "  4. Run and win! 🏆"
    exit 0
elif [ $ERRORS -eq 0 ]; then
    echo -e "${YELLOW}⚠️  WARNINGS: $WARNINGS${NC}"
    echo -e "${GREEN}✅ ERRORS: 0${NC}"
    echo ""
    echo "You can proceed, but review warnings above."
    exit 0
else
    echo -e "${RED}❌ ERRORS: $ERRORS${NC}"
    echo -e "${YELLOW}⚠️  WARNINGS: $WARNINGS${NC}"
    echo ""
    echo "Please fix errors before proceeding."
    exit 1
fi
