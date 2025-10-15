# Quick Reference Guide

**Last Updated:** October 1, 2025

---

## 🎯 At a Glance

**Status:** Phase 1 Ready ✅
**Next Action:** Upload to Colab and run tests
**Time to Completion:** 2-3 days
**Confidence:** High (validated approach)

---

## 📋 Quick Checklist

### ✅ Completed
- [x] Environment setup
- [x] Initial training (RMSE 0.468)
- [x] Data validation (R5_mini)
- [x] Strategy selection (Option 1)
- [x] Documentation complete
- [x] Project compressed (5.7 MB)

### ⏳ Current Task
- [ ] Upload to Google Drive
- [ ] Run Phase 1 tests (10 epochs each)

### 🔜 Coming Up
- [ ] Add NRMSE tracking
- [ ] Full training (100 + 50 epochs)
- [ ] Create submission

---

## 🚀 What to Do Right Now

**1. Upload Project (5 min)**
```bash
File: /Users/ajithsenthil/Desktop/EEGMultiTask.tar.gz
Size: 5.7 MB
Destination: Google Drive
```

**2. Open Colab (2 min)**
- Go to https://colab.research.google.com
- Upload: `Phase1_Quick_Test_Colab.ipynb`
- Enable: T4 GPU

**3. Run Tests (2-3 hours)**
- Execute all cells
- Wait for completion
- Check results

**4. Verify Success**
- Challenge 1: RMSE < 0.6 ✓
- Challenge 2: MAE < 1.0 ✓
- No errors ✓

---

## 📊 Key Numbers

### Your Results So Far
| Metric | Value | Status |
|--------|-------|--------|
| Val RMSE | 0.335 | ✅ Excellent |
| Test RMSE | 0.468 | ✅ Good |
| Training time | ~10 min | ✅ Fast |

### Data Available
| Dataset | Recordings | Subjects | Status |
|---------|------------|----------|--------|
| R1_mini | 60 | 20 | ✅ Tested |
| R5_mini CCD | 60 | 20 | ✅ Validated |
| R5_mini SyS | 20 | 20 | ✅ Available |
| R5 full | ~200-500 | ~100-200 | ⏳ To download |

### Timeline
| Phase | Duration | Status |
|-------|----------|--------|
| Phase 1 (tests) | 2-3 hours | ⏳ Next |
| Phase 2 (download) | 2-4 hours | Pending |
| Phase 3 (train C1) | 8-13 hours | Pending |
| Phase 4 (train C2) | 4-7 hours | Pending |
| Phase 5 (submit) | 1-2 hours | Pending |
| **Total** | **18-30 hours** | **2-3 days** |

---

## 💻 Commands Quick Copy

### Phase 1 Testing (Colab)
```bash
# Challenge 1 test
python EEGMamba/train_challenge1.py \
    --data_dir data \
    --release R5 \
    --mini True \
    --batch_size 128 \
    --epochs 10 \
    --lr 1e-3 \
    --cuda 0

# Challenge 2 test
python EEGMamba/train_challenge2.py \
    --data_dir data \
    --releases R5 \
    --mini True \
    --batch_size 128 \
    --epochs 10 \
    --lr 2e-3 \
    --cuda 0
```

### Full Training (After Phase 1)
```bash
# Challenge 1 full
python EEGMamba/train_challenge1.py \
    --release R5 \
    --mini False \
    --batch_size 128 \
    --epochs 100 \
    --lr 1e-3 \
    --cuda 0

# Challenge 2 full
python EEGMamba/train_challenge2.py \
    --releases R5 \
    --mini False \
    --batch_size 128 \
    --epochs 50 \
    --lr 2e-3 \
    --cuda 0
```

---

## 📖 Documentation Index

**Start Here:**
- `START_HERE.md` - Quickstart guide
- `CURRENT_STATUS.md` - Current progress

**Planning:**
- `OPTION1_PLAN.md` - Detailed plan
- `ACTION_PLAN.md` - Original strategy
- `MINI_TEST_RESULTS.md` - Data findings

**Technical:**
- `COMPLETE_DOCUMENTATION.md` - Full technical docs
- `METRIC_CLARIFICATION.md` - RMSE vs NRMSE
- `QUICK_REFERENCE.md` - This file

**Scripts:**
- `Phase1_Quick_Test_Colab.ipynb` - Test notebook
- `test_mini_releases.py` - Data checker
- `quick_test_challenge*.py` - Test wrappers

---

## 🔧 Troubleshooting

| Problem | Quick Fix |
|---------|-----------|
| No GPU | Runtime → Change runtime → GPU |
| Out of memory | batch_size = 64 |
| Slow download | Be patient (normal) |
| Import error | Rerun pip install cells |
| Session timeout | Use Colab Pro |

---

## 🎓 Key Concepts

**Challenge 1:**
- Task: Predict response time
- Input: 129-channel EEG, 2 seconds
- Output: Time in seconds
- Metric: RMSE
- Target: < 0.45

**Challenge 2:**
- Task: Predict P-factor
- Input: Same EEG format
- Output: P-factor score
- Metric: MAE
- Target: < 0.85

**Dataset:**
- Channels: 129 (EGI HydroCel)
- Sampling: 100 Hz
- Duration: 2 seconds windows
- Tasks: CCD (primary), Symbol Search

---

## 📞 Decision Tree

```
Start Here
    ↓
Upload to Colab
    ↓
Run Phase 1 Tests
    ↓
Tests Pass? ───YES──→ Download Full Data
    │                      ↓
    NO                 Train Full Models
    │                      ↓
    ↓                  Create Submission
Debug & Retry              ↓
    ↓                    DONE! 🎉
    ↑──────────────────────┘
```

---

## ⚡ Speed Reference

**What Takes Time:**
- Data download: 2-4 hours
- Full training C1: 8-13 hours
- Full training C2: 4-7 hours

**What's Fast:**
- Phase 1 tests: 2-3 hours
- Creating submission: 1-2 hours
- Setup/config: Minutes

**Total:** ~2-3 days with overnight training

---

## 🎯 Success Criteria

**Phase 1:**
- RMSE < 0.6 ✓
- MAE < 1.0 ✓
- No errors ✓

**Full Training:**
- RMSE < 0.45
- MAE < 0.85
- Models converge

**Submission:**
- File < 100 MB
- All files present
- Inference works

---

## 💡 Pro Tips

1. **Use Colab Pro** - No session limits
2. **Keep browser open** - Prevents disconnect
3. **Save checkpoints** - Automatic in scripts
4. **Monitor first 10 min** - Catch errors early
5. **Document results** - For iteration

---

## 📱 Contact Points

**Competition:**
- Website: https://eeg2025.github.io
- GitHub: https://github.com/eeg2025/startkit
- Issues: https://github.com/eeg2025/startkit/issues

**Tools:**
- EEGDash: https://eeglab.org/EEGDash
- Braindecode: https://braindecode.org

---

## 🎉 You're Ready!

Everything is prepared. Just:
1. Upload the tar.gz
2. Open the Colab notebook
3. Run it
4. Check back in 2-3 hours

**Good luck!** 🚀
