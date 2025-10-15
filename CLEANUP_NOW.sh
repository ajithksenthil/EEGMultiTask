#!/bin/bash
# Quick Git Cleanup Script
# Removes large data files from git tracking

set -e  # Exit on error

echo "======================================"
echo "Git Repository Cleanup Script"
echo "======================================"
echo ""

# Check if we're in a git repo
if [ ! -d .git ]; then
    echo "ERROR: Not in a git repository!"
    exit 1
fi

# Show current status
echo "Current repository size:"
du -sh .git
echo ""

# Backup check
echo "⚠️  WARNING: This will remove large files from git tracking"
echo "Make sure you have a backup if needed!"
echo ""
read -p "Continue? (yes/no): " -r
if [[ ! $REPLY =~ ^[Yy]es$ ]]; then
    echo "Cleanup cancelled."
    exit 0
fi

echo ""
echo "Step 1: Removing large data files from git tracking..."

# Remove data directories from git (but keep files on disk)
git rm -r --cached R1_mini_L100_bdf/ 2>/dev/null || echo "R1_mini_L100_bdf/ already removed or not tracked"
git rm -r --cached data/ 2>/dev/null || echo "data/ already removed or not tracked"
git rm -r --cached venv/ 2>/dev/null || echo "venv/ already removed or not tracked"

# Remove any .bdf files that might be elsewhere
find . -name "*.bdf" -not -path "./.git/*" -not -path "./venv/*" | while read file; do
    git rm --cached "$file" 2>/dev/null || true
done

# Remove any .pt/.pth files
find . -name "*.pt" -not -path "./.git/*" -not -path "./venv/*" | while read file; do
    git rm --cached "$file" 2>/dev/null || true
done
find . -name "*.pth" -not -path "./.git/*" -not -path "./venv/*" | while read file; do
    git rm --cached "$file" 2>/dev/null || true
done

echo "Done removing from tracking."
echo ""

echo "Step 2: Adding .gitignore..."
git add .gitignore

echo ""
echo "Step 3: Committing changes..."
git commit -m "Remove large data files from git tracking and add .gitignore

- Removed R1_mini_L100_bdf/ (241 .bdf files)
- Removed data/ directory
- Removed venv/ directory
- Added comprehensive .gitignore
- Repository now tracks only code and documentation"

echo ""
echo "✅ Cleanup complete!"
echo ""
echo "Repository status:"
git status --short

echo ""
echo "======================================"
echo "Next Steps:"
echo "======================================"
echo ""
echo "1. Repository is now clean (data files untracked)"
echo "2. Files are still on your disk (not deleted)"
echo "3. .gitignore will prevent re-adding them"
echo ""
echo "To shrink .git directory size, run:"
echo "  git gc --aggressive --prune=now"
echo ""
echo "This may take a few minutes but will reduce .git size significantly."
echo ""
read -p "Run git gc now? (yes/no): " -r
if [[ $REPLY =~ ^[Yy]es$ ]]; then
    echo ""
    echo "Running git gc (this may take 2-5 minutes)..."
    git gc --aggressive --prune=now
    echo ""
    echo "New repository size:"
    du -sh .git
    echo ""
    echo "✅ All done! Repository is now optimized."
else
    echo ""
    echo "Skipping git gc. Run it manually later to reduce .git size."
fi

echo ""
echo "======================================"
echo "Summary:"
echo "======================================"
echo "✅ Large files removed from git tracking"
echo "✅ .gitignore added"
echo "✅ Files still on disk in their original locations"
echo "✅ Ready for GitHub (after git gc)"
echo ""
echo "You can now safely push to GitHub!"
