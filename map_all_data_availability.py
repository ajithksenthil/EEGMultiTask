"""
Map ALL available tasks across ALL releases.
This will tell us exactly what data we have access to.
"""

from eegdash.dataset import EEGChallengeDataset
from pathlib import Path
import pandas as pd

# All possible releases
RELEASES = ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "R9", "R10", "R11"]

# All possible tasks (based on HBN dataset)
TASKS = [
    "contrastChangeDetection",  # CCD
    "symbolSearch",             # SyS
    "sequenceLearning",         # SL (6-target and 8-target)
    "restingState",             # RS
    "surroundSuppression",      # SuS
    "movieWatching",            # MW
    # Movies
    "despicableMe",
    "diaryOfAWimpyKid",
    "thePresent",
    "funWithFractals",
]

DATA_DIR = Path("data/mapping_test")
DATA_DIR.mkdir(parents=True, exist_ok=True)

def test_availability(release, task, mini=True):
    """Test if a release+task combination exists."""
    try:
        dataset = EEGChallengeDataset(
            release=release,
            task=task,
            mini=mini,
            cache_dir=DATA_DIR / f"{release}_{task}"
        )

        if len(dataset.datasets) > 0:
            # Get subject count
            subjects = set([d.description.get('subject', 'unknown')
                          for d in dataset.datasets])

            return {
                'available': True,
                'recordings': len(dataset.datasets),
                'subjects': len(subjects)
            }
        else:
            return {'available': False, 'recordings': 0, 'subjects': 0}

    except Exception as e:
        return {'available': False, 'recordings': 0, 'subjects': 0, 'error': str(e)}


if __name__ == "__main__":
    print("="*80)
    print("MAPPING ALL AVAILABLE DATA")
    print("Testing mini releases to understand data structure...")
    print("="*80)
    print()

    results = []

    for release in RELEASES:
        print(f"\n{'='*80}")
        print(f"Testing Release: {release}")
        print(f"{'='*80}")

        for task in TASKS:
            print(f"  Testing {task}...", end=" ")

            result = test_availability(release, task, mini=True)

            if result['available']:
                print(f"✅ {result['recordings']} recordings, {result['subjects']} subjects")
                results.append({
                    'Release': release,
                    'Task': task,
                    'Available': 'YES',
                    'Recordings': result['recordings'],
                    'Subjects': result['subjects']
                })
            else:
                print(f"❌ Not available")
                results.append({
                    'Release': release,
                    'Task': task,
                    'Available': 'NO',
                    'Recordings': 0,
                    'Subjects': 0
                })

    # Create summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)

    df = pd.DataFrame(results)

    # Pivot table: Tasks as rows, Releases as columns
    pivot = df.pivot(index='Task', columns='Release', values='Available')
    pivot = pivot.fillna('NO')

    print("\nTask-Release Matrix (Mini Datasets):")
    print(pivot.to_string())

    # Summary by task
    print("\n" + "-"*80)
    print("Summary by Task:")
    print("-"*80)

    for task in TASKS:
        task_data = df[df['Task'] == task]
        available_in = task_data[task_data['Available'] == 'YES']

        if len(available_in) > 0:
            total_recordings = available_in['Recordings'].sum()
            total_subjects = available_in['Subjects'].sum()
            releases_list = ', '.join(available_in['Release'].tolist())

            print(f"{task:30s}: {len(available_in):2d} releases "
                  f"({total_recordings:4d} recordings, {total_subjects:3d} subjects)")
            print(f"{'':30s}  Available in: {releases_list}")
        else:
            print(f"{task:30s}: NOT FOUND in any mini release")

    # Summary by release
    print("\n" + "-"*80)
    print("Summary by Release:")
    print("-"*80)

    for release in RELEASES:
        release_data = df[df['Release'] == release]
        available_tasks = release_data[release_data['Available'] == 'YES']

        if len(available_tasks) > 0:
            total_recordings = available_tasks['Recordings'].sum()
            total_subjects = available_tasks['Subjects'].max()  # Max since same subjects
            tasks_list = ', '.join(available_tasks['Task'].tolist())

            print(f"{release}: {len(available_tasks)} tasks "
                  f"({total_recordings} total recordings, ~{total_subjects} subjects)")
            print(f"{'':6s} Tasks: {tasks_list}")
        else:
            print(f"{release}: NO TASKS AVAILABLE")

    # Save results
    output_file = "data_availability_map.csv"
    df.to_csv(output_file, index=False)
    print(f"\n✅ Results saved to: {output_file}")

    # Recommendations
    print("\n" + "="*80)
    print("RECOMMENDATIONS")
    print("="*80)

    # For Challenge 1
    passive_tasks = ['restingState', 'surroundSuppression', 'movieWatching',
                     'despicableMe', 'diaryOfAWimpyKid', 'thePresent', 'funWithFractals']
    passive_data = df[(df['Task'].isin(passive_tasks)) & (df['Available'] == 'YES')]

    print("\n📊 Challenge 1 (Cross-Task Transfer):")
    if len(passive_data) > 0:
        print(f"  ✅ Passive tasks available for pretraining:")
        for _, row in passive_data.iterrows():
            print(f"     - {row['Task']} in {row['Release']}: "
                  f"{row['Recordings']} recordings")
        print(f"  Recommendation: Pretrain on passive tasks, fine-tune on CCD")
    else:
        print(f"  ⚠️ NO passive tasks found in mini releases")
        print(f"  Recommendation: Train directly on CCD or check full releases")

    # For Challenge 2
    all_available = df[df['Available'] == 'YES']
    unique_tasks = all_available['Task'].unique()

    print("\n📊 Challenge 2 (P-Factor Prediction):")
    print(f"  Available tasks across all mini releases: {len(unique_tasks)}")
    for task in unique_tasks:
        task_info = all_available[all_available['Task'] == task]
        total_recs = task_info['Recordings'].sum()
        releases = ', '.join(task_info['Release'].unique())
        print(f"     - {task}: {total_recs} recordings across {releases}")

    if len(unique_tasks) >= 3:
        print(f"  ✅ Multiple tasks available - can do multi-task learning")
    else:
        print(f"  ⚠️ Limited tasks - may need to check full releases")

    print("\n" + "="*80)
    print("NEXT STEPS:")
    print("="*80)
    print("1. Review the data availability map above")
    print("2. Decide on training strategy:")
    print("   - Option A: Use only available tasks (faster)")
    print("   - Option B: Download more releases to get all tasks (optimal)")
    print("3. Update training scripts based on available data")
    print("="*80)
