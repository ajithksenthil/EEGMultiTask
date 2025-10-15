# Training Strategy Clarification

**Critical Question:** What tasks should we train on?

---

## 🔍 What the Competition Actually Says

### Challenge 1: Cross-Task Transfer Learning
**Goal:** Predict response time in Contrast Change Detection (CCD)

**Official Guidance:**
- "Participants can leverage **multiple datasets and experimental paradigms** to train their models"
- **Recommended:** "Use passive activities for pretraining, then fine-tune for CCD task"
- Inference: On CCD dataset

**Key Insight:** Cross-task transfer = train on other tasks, transfer to CCD

### Challenge 2: P-Factor Prediction
**Goal:** Predict psychopathology factor

**Official Guidance:**
- "Encourage participants to **use all tasks** to make the inference"
- "At inference stage, we will only use XXX task to predict metrics"
- Starter kit note: "you are encouraged to train your models on **all complete releases, using data from all the tasks you deem relevant**"

**Key Insight:** Train on all available tasks!

---

## 📊 What This Means

### Challenge 1 Strategy

**Recommended Approach:**
1. **Pretrain** on passive tasks (RS, SuS, MW)
2. **Fine-tune** on CCD (target task)
3. **Inference** on CCD

**Why?** This is the "cross-task transfer" challenge!

**Alternative (simpler):**
- Just train on CCD directly (what we've been doing)
- Less optimal but faster
- Still valid submission

### Challenge 2 Strategy

**Recommended Approach:**
1. **Train on ALL available tasks** (CCD, SyS, RS, SuS, MW, SL)
2. Learn subject-invariant representations
3. **Inference** on one specific task (TBD by organizers)

**Why?** Need to generalize across subjects AND tasks!

---

## 🎯 Our Current Approach vs Optimal

### What We've Been Planning (Option 1)

**Challenge 1:**
- ❌ Train ONLY on CCD
- ⚠️ Missing the "cross-task transfer" aspect
- ⚠️ Not using pretraining recommendation

**Challenge 2:**
- ❌ Train ONLY on CCD (or CCD + SyS from R5)
- ⚠️ Missing other tasks
- ⚠️ Not using all available data

**Result:** Will work, but suboptimal performance

### What We SHOULD Be Doing (Optimal)

**Challenge 1:**
- ✅ Pretrain on passive tasks (RS, SuS, MW) from all releases
- ✅ Fine-tune on CCD
- ✅ Follows competition recommendation

**Challenge 2:**
- ✅ Train on ALL tasks (CCD, SyS, RS, SuS, MW, SL) from all releases
- ✅ Learn cross-task representations
- ✅ Follows competition recommendation

**Result:** Better generalization, higher scores

---

## 🗺️ Available Tasks & Releases

### From Our Testing

**R5_mini has:**
- ✅ CCD (60 recordings)
- ✅ SyS (20 recordings)
- ❌ NO passive tasks (RS, SuS, MW)
- ❌ NO sequence learning (SL)

**Other releases likely have:**
- R1, R2, R3, etc. → Different task combinations
- Need to map which release has which task

### What We Need to Find

**For Challenge 1 (pretraining):**
- Which releases have Resting State?
- Which releases have Surround Suppression?
- Which releases have Movie Watching?

**For Challenge 2 (all tasks):**
- All of the above
- Plus Sequence Learning
- Plus Symbol Search
- Plus CCD

---

## 💡 Revised Strategy Options

### Option A: Quick & Simple (What We Planned)
**Pros:**
- Fast (2-3 days)
- Already validated
- Will produce submission

**Cons:**
- Not optimal
- Missing cross-task transfer (C1)
- Missing multi-task learning (C2)
- Lower scores

**Use When:** Time-constrained, just want to complete

### Option B: Competition-Recommended (Better)
**Pros:**
- Follows competition guidance
- Better performance expected
- True "cross-task transfer"
- Uses all data

**Cons:**
- Need to find other releases/tasks
- More complex data loading
- 4-6 days timeline
- More downloads

**Use When:** Want competitive scores

### Option C: Hybrid Approach
**Phase 1:**
- Quick validation on CCD only (2 days)
- Get baseline submission

**Phase 2:**
- Add pretraining if time permits
- Iterate to improve scores

---

## 🔧 What Needs to Change

### For Challenge 1 (Cross-Task Transfer)

**Current Code:**
```python
# Just loads CCD
datasets = load_hbn_for_challenge1(
    data_dir=Path(args.data_dir),
    release=args.release,  # "R5"
    mini=args.mini
)
```

**Optimal Code:**
```python
# Load passive tasks for pretraining
pretrain_datasets = []
for task in ["restingState", "surroundSuppression", "movieWatching"]:
    for release in ["R1", "R2", "R3", "R4"]:  # Which have these?
        dataset = load_task_data(release, task, mini=False)
        pretrain_datasets.append(dataset)

# Pretrain model on passive tasks
pretrain_model(model, pretrain_datasets, epochs=50)

# Load CCD for fine-tuning
finetune_dataset = load_hbn_for_challenge1(
    release="R5", task="CCD"
)

# Fine-tune on CCD
finetune_model(model, finetune_dataset, epochs=50)
```

### For Challenge 2 (Multi-Task)

**Current Code:**
```python
# Just loads one task from R5
datasets = load_hbn_for_challenge2(
    releases=["R5"],  # Only R5
    mini=args.mini
)
```

**Optimal Code:**
```python
# Load ALL tasks from ALL releases
all_tasks = [
    "contrastChangeDetection",
    "symbolSearch",
    "sequenceLearning",
    "restingState",
    "surroundSuppression",
    "movieWatching"
]

all_datasets = []
for release in ["R1", "R2", "R3", "R4", "R5", ...]:
    for task in all_tasks:
        try:
            dataset = load_task_data(release, task, mini=False)
            all_datasets.append(dataset)
        except:
            continue  # Skip if task not in release

# Train on all tasks
train_multitask(model, all_datasets, epochs=100)
```

---

## 📋 Action Items to Clarify

### Immediate Questions to Answer

1. **Which releases contain which tasks?**
   - Need to test R1-R11 for each task
   - Create task-release mapping

2. **How much data is actually available?**
   - Passive tasks: How many subjects?
   - All tasks combined: Total size?

3. **What's the download size?**
   - All releases full: How many GB?
   - Feasible to download all?

4. **Time tradeoff:**
   - Simple (CCD only): 2-3 days
   - Optimal (all tasks): 5-7 days
   - Worth it?

---

## 🎯 Recommended Next Steps

### Step 1: Map Available Data (1 hour)
Create `test_all_releases_tasks.py`:
```python
releases = ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "R9", "R10", "R11"]
tasks = [
    "contrastChangeDetection",
    "symbolSearch",
    "sequenceLearning",
    "restingState",
    "surroundSuppression",
    "movieWatching"
]

# Test each combination
for release in releases:
    for task in tasks:
        try:
            dataset = EEGChallengeDataset(
                release=release,
                task=task,
                mini=True
            )
            if len(dataset.datasets) > 0:
                print(f"✅ {release} has {task}: {len(dataset.datasets)} recordings")
        except:
            print(f"❌ {release} does NOT have {task}")
```

### Step 2: Decide Strategy (based on findings)

**If passive tasks easily accessible:**
→ Go with Option B (competition-recommended)

**If passive tasks scattered/missing:**
→ Go with Option A (CCD only, but faster)

**If time permits:**
→ Go with Option C (hybrid - baseline first, then enhance)

### Step 3: Update Training Pipeline

Based on Step 2 decision, modify:
- Data loading functions
- Training scripts
- Timeline estimates

---

## 🤔 Your Question is Valid!

You're absolutely right to question:

**"Should it already be training on all the tasks to begin with?"**

**Answer:**
- **For Challenge 2:** YES! Should use all tasks
- **For Challenge 1:** RECOMMENDED to use pretraining on passive tasks
- **Our approach:** Was simplified (CCD only) for speed

**Bottom line:** We've been doing the "quick & simple" approach when the competition recommends the "use all tasks" approach!

---

## 💭 My Recommendation

**Let's do this:**

1. **Run the mapping script** (30 min) to see what's actually available
2. **Decide based on findings:**
   - If easy to access all tasks → Do it properly (Option B)
   - If complicated → Stick with simple (Option A) to complete in time
3. **Proceed with chosen strategy**

**Want me to create the mapping script now?**

This will tell us exactly what's available and help us make an informed decision!
