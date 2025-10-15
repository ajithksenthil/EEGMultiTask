#!/bin/bash
# Fresh Git Repository Start
# This creates a new clean repository without large file history

set -e

echo "======================================"
echo "Fresh Git Repository Setup"
echo "======================================"
echo ""
echo "⚠️  WARNING: This will create a NEW git repository"
echo "   - Current commit history will be saved as backup"
echo "   - You'll start with a single clean commit"
echo "   - Repository will be < 50 MB (no data files)"
echo ""

read -p "Continue? (yes/no): " -r
if [[ ! $REPLY =~ ^[Yy]es$ ]]; then
    echo "Cancelled."
    exit 0
fi

echo ""
echo "Step 1: Backing up current .git directory..."
if [ -d .git ]; then
    mv .git .git.backup
    echo "✅ Backup saved to .git.backup"
else
    echo "No .git directory found"
fi

echo ""
echo "Step 2: Removing git submodules (if any)..."
rm -rf EEGMamba/.git startkit/.git 2>/dev/null || true
echo "✅ Submodules cleaned"

echo ""
echo "Step 3: Initializing fresh git repository..."
git init
git branch -M main
echo "✅ New repository initialized"

echo ""
echo "Step 4: Adding .gitignore..."
git add .gitignore
git commit -m "Add .gitignore"

echo ""
echo "Step 5: Adding all code files..."
git add .

echo ""
echo "Files to be committed:"
git status --short | head -20

echo ""
read -p "Add these files? (yes/no): " -r
if [[ ! $REPLY =~ ^[Yy]es$ ]]; then
    echo "Skipping file add. You can add them manually."
else
    git commit -m "Initial commit: EEGMamba for EEG2025 Challenge

- Updated Challenge 2 to use externalizing instead of p_factor
- Complete preprocessing pipeline for HBN-EEG dataset
- EEGMamba model adapted for 129 channels
- Training scripts for both challenges
- Comprehensive documentation"

    echo "✅ Clean commit created"
fi

echo ""
echo "Step 6: Checking repository size..."
du -sh .git
echo ""

echo "======================================"
echo "✅ Fresh repository created!"
echo "======================================"
echo ""
echo "Repository status:"
git log --oneline
echo ""
git status
echo ""

echo "======================================"
echo "Next Steps:"
echo "======================================"
echo ""
echo "1. Verify the repository looks good:"
echo "   git log"
echo "   git status"
echo ""
echo "2. Add your GitHub remote:"
echo "   git remote add origin https://github.com/ajithksenthil/EEGMultiTask.git"
echo ""
echo "3. Push to GitHub (may need force since it's a new history):"
echo "   git push -u origin main --force"
echo ""
echo "   ⚠️  Note: --force is needed because we're replacing the history"
echo "   This is safe since we're the only ones working on it"
echo ""
echo "4. If needed, restore old .git:"
echo "   rm -rf .git && mv .git.backup .git"
echo ""
echo "Backup location: .git.backup (safe to delete after successful push)"
