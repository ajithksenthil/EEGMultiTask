# Challenge 2 Update Summary

## What Changed?

The EEG Foundation Challenge 2025 organizers have updated **Challenge 2** to make it more accessible:

**Original**: Predict 4 psychopathology factors (p-factor, attention, internalizing, externalizing)
**Updated**: Predict **externalizing** factor only

This change simplifies the challenge while maintaining its clinical relevance.

---

## What is Externalizing?

**Externalizing** refers to a dimension of behavior problems characterized by:
- Aggression
- Hyperactivity
- Delinquent behavior
- Impulsivity
- Rule-breaking

It's measured using the Child Behavior Checklist (CBCL) and is one of the core dimensions of psychopathology in children and adolescents.

---

## Changes Made to Codebase

All files have been updated to use `externalizing` instead of `p_factor`:

### 1. Data Loading (`preprocessing_hbn.py`)
**Changed:**
- Description fields: `"p_factor"` → `"externalizing"`
- Filtering logic: `ds.description["p_factor"]` → `ds.description["externalizing"]`

**Location:** Lines 357, 384, 487, 502

### 2. Starter Kit (`startkit/challenge_2.py`)
**Changed:**
- Variable names: `p_factor` → `externalizing`
- Description fields and comments updated

**Location:** Lines 145, 210-211, 231, 246

### 3. Model (`models/model_for_challenge2.py`)
**Changed:**
- Docstrings: "P-Factor Prediction" → "Externalizing Prediction"
- Comments: "p-factor scores" → "externalizing scores"

### 4. Training Script (`train_challenge2.py`)
**Changed:**
- Module docstring updated
- Parser description updated

### 5. Documentation Files
**Changed:**
- `README_COMPETITION.md`: All references updated
- `submission.py`: Comments and variable names updated
- Metric clarified: MAE → **Normalized RMSE (NRMSE)**

---

## Metric Update

Challenge 2 now uses the same metric as Challenge 1:

**Metric**: Normalized Root Mean Squared Error (NRMSE)
```
NRMSE = RMSE / std(y_true)
     = sqrt(mean((y_pred - y_true)^2)) / std(y_true)
```

**Loss Function**: MSE (Mean Squared Error)

---

## Dataset Verification

The HBN-EEG dataset contains all 4 psychopathology factors in `participants.tsv`:

```
p_factor | attention | internalizing | externalizing
```

**Example values** (from R5 mini):
- Subject 1: externalizing = -0.224
- Subject 2: externalizing = 0.115
- Subject 3: externalizing = -0.685

All subjects with valid EEG data have externalizing scores (no missing values after filtering).

---

## What Stays the Same?

1. **Model Architecture**: No changes needed
   - Still regression (continuous output)
   - Same input: (batch, 129, 200)
   - Same output: (batch, 1)

2. **Training Strategy**: No changes needed
   - Multi-task training across all paradigms
   - Subject-level cross-validation
   - Early stopping on validation loss

3. **Preprocessing Pipeline**: No changes needed
   - Same EEG preprocessing steps
   - Same windowing strategy (4s windows, 2s stride)
   - Same filtering (0.5-50 Hz, 100 Hz sampling)

4. **EEGMamba Backbone**: No changes needed
   - Same architecture
   - Same pretrained weights can be used
   - Same regression head

---

## Next Steps

1. **Test Data Loading** ✅
   ```bash
   cd EEGMamba
   python -c "from preprocessing.preprocessing_hbn import load_hbn_for_challenge2; \
              import pathlib; \
              ds = load_hbn_for_challenge2(pathlib.Path('../data'), ['R5'], True); \
              print(f'Loaded {len(ds)} windows')"
   ```

2. **Quick Training Test**
   ```bash
   cd EEGMamba
   python train_challenge2.py \
       --data_dir ../data \
       --releases R5 \
       --mini True \
       --batch_size 32 \
       --epochs 2 \
       --lr 2e-3
   ```

3. **Full Training** (when ready)
   - Use all releases (R1-R11)
   - Train for 50+ epochs
   - Use pretrained weights
   - Monitor NRMSE metric

---

## Files Modified

```
✅ EEGMamba/preprocessing/preprocessing_hbn.py
✅ EEGMamba/models/model_for_challenge2.py
✅ EEGMamba/train_challenge2.py
✅ startkit/challenge_2.py
✅ README_COMPETITION.md
✅ submission.py
```

---

## Competition Weights

**Challenge 1**: 30% of final score
**Challenge 2**: 70% of final score

Focus on Challenge 2 (externalizing prediction) for maximum impact!

---

## Questions?

If you encounter issues:
1. Check that data files have `externalizing` column in `participants.tsv`
2. Verify no NaN values in externalizing column
3. Test with mini release first before full training

---

**Last Updated**: 2025-10-15
**Status**: ✅ Ready for Training
