"""Test all mini releases to validate pipeline."""
import sys
from pathlib import Path
sys.path.append('EEGMamba')

from eegdash.dataset import EEGChallengeDataset

# Test configuration
TASKS = [
    "contrastChangeDetection",  # Challenge 1 target
    "restingState",             # Pretraining
    "surroundSuppression",      # Pretraining
    "sequenceLearning",         # Additional active
    "symbolSearch",             # Additional active
]

RELEASE = "R5"
DATA_DIR = Path("data")

def test_task(task_name, release="R5", mini=True):
    """Test if a task can be loaded."""
    try:
        print(f"\n{'='*60}")
        print(f"Testing: {task_name}")
        print(f"{'='*60}")

        dataset = EEGChallengeDataset(
            task=task_name,
            release=release,
            cache_dir=DATA_DIR / task_name,
            mini=mini
        )

        print(f"\n✅ SUCCESS: {task_name}")
        print(f"   - Recordings: {len(dataset.datasets)}")

        # Get unique subjects
        subjects = set()
        for d in dataset.datasets:
            subjects.add(d.description.get('subject', 'unknown'))
        print(f"   - Subjects: {len(subjects)}")

        # Get first recording
        if len(dataset.datasets) > 0:
            raw = dataset.datasets[0].raw
            print(f"   - Channels: {len(raw.ch_names)}")
            print(f"   - Duration: {raw.times[-1]:.1f}s")
            print(f"   - Sfreq: {raw.info['sfreq']}Hz")

            # Check for P-factor
            if hasattr(dataset.datasets[0].description, 'p_factor'):
                p_factor = dataset.datasets[0].description.p_factor
                print(f"   - P-factor available: {p_factor}")

            # Check for annotations/events
            print(f"   - Annotations: {len(raw.annotations)}")
            if len(raw.annotations) > 0:
                unique_descriptions = set(raw.annotations.description)
                print(f"   - Unique event types: {len(unique_descriptions)}")
                print(f"   - Event types: {list(unique_descriptions)[:5]}...")  # Show first 5

        return True

    except Exception as e:
        print(f"\n❌ FAILED: {task_name}")
        print(f"   Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("="*60)
    print("Testing Mini Release Downloads and Data Loading")
    print("="*60)
    print(f"Release: {RELEASE}_mini")
    print(f"Data directory: {DATA_DIR.absolute()}")
    print("="*60)

    results = {}
    for task in TASKS:
        results[task] = test_task(task, release=RELEASE, mini=True)
        print()  # Add spacing

    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)

    success = [k for k, v in results.items() if v]
    failed = [k for k, v in results.items() if not v]

    print(f"\n✅ Successful: {len(success)}/{len(TASKS)}")
    for task in success:
        print(f"   - {task}")

    if failed:
        print(f"\n❌ Failed: {len(failed)}/{len(TASKS)}")
        for task in failed:
            print(f"   - {task}")

    print("\n" + "="*60)
    print("RECOMMENDATIONS")
    print("="*60)

    if len(success) >= 1 and "contrastChangeDetection" in success:
        print("\n✅ Good news! At least CCD works, which is the main target.")
        print("\nNext steps:")
        print("1. Test Challenge 1 training on CCD mini (10 epochs)")
        print("2. If successful, scale to full R5 dataset")
        if len(success) > 1:
            print(f"3. Consider using {', '.join([t for t in success if t != 'contrastChangeDetection'])} for additional training")

    elif len(success) > 0:
        print("\n⚠️ CCD didn't load but other tasks did.")
        print(f"Available tasks: {', '.join(success)}")
        print("\nYou may need to:")
        print("1. Check if CCD is in a different release")
        print("2. Try downloading CCD manually")
        print("3. Verify task naming convention")

    else:
        print("\n❌ No tasks loaded successfully.")
        print("\nTroubleshooting steps:")
        print("1. Check internet connection")
        print("2. Verify eegdash installation: pip install eegdash --upgrade")
        print("3. Check competition data availability")
        print("4. Try manual download from competition website")

    print("\n" + "="*60)
