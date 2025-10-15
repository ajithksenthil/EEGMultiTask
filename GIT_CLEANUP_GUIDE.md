# Git Cleanup Guide

## Problem Identified

Your git repository currently tracks **large data files** (.bdf files) that should not be in version control. These files are bloating your repository size and making it difficult to push to GitHub.

---

## What's Currently Tracked

The following large files are in your git history:
- **BDF files** (EEG data): Multiple .bdf files from R1_mini_L100_bdf/ directory
- These files show as deleted (D) in `git status` but are still in git history

---

## Solution

### Option 1: Quick Solution (Recommended for New Repo)

If you haven't pushed to GitHub yet or don't need to preserve history:

```bash
# 1. Remove all tracked large files from git
git rm -r --cached R1_mini_L100_bdf/
git rm -r --cached data/ 2>/dev/null || true
git rm -r --cached venv/ 2>/dev/null || true

# 2. Commit the removal
git add .gitignore
git commit -m "Remove large data files and add .gitignore"

# 3. Verify
git status
```

### Option 2: Complete History Cleanup (If Already Pushed)

If you've already pushed to GitHub and want to clean history:

```bash
# WARNING: This rewrites git history. Coordinate with team first!

# 1. Install git-filter-repo (if not installed)
# macOS:
brew install git-filter-repo

# 2. Backup your repo first!
cp -r ../EEGMultiTask ../EEGMultiTask_backup

# 3. Remove large files from entire history
git filter-repo --path R1_mini_L100_bdf --invert-paths
git filter-repo --path data --invert-paths
git filter-repo --path venv --invert-paths

# 4. Add .gitignore and commit
git add .gitignore
git commit -m "Add .gitignore after cleanup"

# 5. Force push (if remote exists)
# WARNING: This will overwrite remote history
git push origin main --force
```

---

## What the .gitignore Now Excludes

✅ **Data Files**: All EEG data (.bdf, .edf, .fif, .set)
✅ **Model Weights**: All .pt, .pth checkpoint files
✅ **Virtual Environment**: venv/ directory (1.1GB)
✅ **Cache Files**: __pycache__, .ipynb_checkpoints
✅ **IDE Files**: .vscode, .idea, .DS_Store
✅ **Results**: logs/, outputs/, experiments/
✅ **Large Archives**: *.zip files

---

## Verification Steps

After cleanup:

```bash
# Check repository size
du -sh .git

# Should be much smaller (< 50MB for code only)

# Check what's tracked
git ls-files | grep -E "\.(bdf|pt|pth)$"

# Should return nothing or very few small files

# Check status
git status

# Should show clean or only code files
```

---

## Best Practices Going Forward

### What SHOULD be in Git:
- ✅ Source code (.py files)
- ✅ Configuration files
- ✅ Documentation (.md files)
- ✅ Notebooks (without outputs)
- ✅ Requirements files
- ✅ Small reference files

### What should NOT be in Git:
- ❌ Data files (.bdf, .edf, etc.)
- ❌ Model weights (*.pt, *.pth)
- ❌ Virtual environments (venv/)
- ❌ Large results/logs
- ❌ Binary files > 10MB

---

## File Size Recommendations

Before adding files to git:

```bash
# Check file size
ls -lh filename

# If > 10MB, consider:
# 1. Add to .gitignore
# 2. Use Git LFS (Large File Storage)
# 3. Store externally (Google Drive, Dropbox, etc.)
```

---

## Recommended Workflow

### For Data:
```bash
# Store data externally
# Document in README.md where to download data

# Example in README:
# Data: Download from [competition website]
# Place in: EEGMultiTask/data/
```

### For Model Weights:
```bash
# Store on Google Drive or similar
# Share link in README

# Or use Git LFS for specific files:
git lfs track "*.pt"
git lfs track "*.pth"
git add .gitattributes
```

---

## Current Repository Status

Before cleanup:
- .git directory size: **2.6 GB** ⚠️
- BDF files tracked: **241 files** ⚠️
- Recommended: **URGENT - Clean up before pushing to GitHub!**

After cleanup:
- Expected .git size: < 50MB
- Only code and documentation tracked
- Ready for GitHub

---

## Quick Start After Cleanup

```bash
# 1. Clean up
git rm -r --cached R1_mini_L100_bdf/
git add .gitignore
git commit -m "Remove data files and add .gitignore"

# 2. Add remote (if needed)
git remote add origin https://github.com/yourusername/EEGMultiTask.git

# 3. Push
git push -u origin main

# Repository should now be clean and manageable
```

---

## Need Help?

If cleanup fails:
1. Make sure you have a backup: `cp -r ../EEGMultiTask ../EEGMultiTask_backup`
2. Start fresh: Create new repo with only code
3. Use `.gitignore` from the start

---

**Created**: 2025-10-15
**Status**: Ready to clean up
