# Day 26 — Drift: When Live Data Changes

**Time:** ~6 hours · **You need:** Week 1 (features, train/test data), Week 2 (production model). Your `src/churn_platform/drift.py` has TODO stubs.

## 1. The idea

Your churn model learned from old data. The real world changes. New customers are younger. Prices go up. A new product plan appears. The model still runs. It still answers. But its answers slowly become wrong. Nothing crashes. This silent problem is called **drift**.

New words, defined simply:

- **Drift:** live data slowly becomes different from the data the model trained on.
- **Data drift:** the input features change. Example: the average `monthly_charges` of new customers is much higher than in the training data. You can measure this without knowing the true answers.
- **Concept drift:** the relationship between inputs and the answer changes. Example: high charges used to mean "likely to churn." After a price change for everyone, high charges no longer mean that. The inputs look similar, but the meaning changed. Concept drift is harder to measure, because you need true answers, and true churn answers arrive weeks later.
- **Reference data:** the old data you compare against. Usually the training data, or data from when the model was known to work well.
- **Current data:** new live data, for example this week's customers.
- **Bin:** a group for values in a range. Example bins for `monthly_charges`: low (0–50), mid (51–80), high (over 80). Bins turn many numbers into a few groups.
- **Share:** the fraction of rows in a bin. If 40 of 100 rows are in the low bin, the share is 0.40.
- **PSI:** short for **Population Stability Index**. One number that measures how much the shares changed between reference and current data. PSI near 0 means "same." Larger PSI means "more change."
- **Threshold:** a limit value. If PSI passes the threshold, you alert a human. An **alert** is a message that says "look at this now."

DevOps analogy: drift monitoring is like CPU and error-rate monitoring for servers. The server is up, but the numbers tell you it is becoming unhealthy. For models, PSI is one of those numbers.

Common PSI thresholds used in industry:

- PSI below 0.10: stable. No action.
- PSI from 0.10 to 0.25: watch. Look closer.
- PSI above 0.25: alert. Investigate now. Retraining may be needed (Day 27).

These are rules of thumb, not laws. A **rule of thumb** is a practical guide that works often but not always. You tune thresholds for your own data over time.

## 2. Worked example

Tiny example with 3 bins. Reference shares and current shares for one feature:

| Bin | Reference share (expected) | Current share (actual) |
|---|---|---|
| Low | 0.50 | 0.20 |
| Mid | 0.30 | 0.30 |
| High | 0.20 | 0.50 |

The PSI formula, per bin: `(actual − expected) × ln(actual ÷ expected)`. `ln` is the natural logarithm. In Python it is `math.log`. You do not need logarithm theory. You only need: when actual equals expected, the term is 0. When they differ, the term is positive. Bigger difference, bigger term.

Compute each bin:

- Low: (0.20 − 0.50) × ln(0.20 ÷ 0.50) = (−0.30) × (−0.9163) = 0.2749
- Mid: (0.30 − 0.30) × ln(0.30 ÷ 0.30) = 0 × 0 = 0.0000
- High: (0.50 − 0.20) × ln(0.50 ÷ 0.20) = 0.30 × 0.9163 = 0.2749

PSI = 0.2749 + 0.0000 + 0.2749 = **0.5498**. That is above 0.25, so: **alert**. The data changed a lot. Many customers moved from the low bin to the high bin.

Two more reference points, computed with the same formula:

- Same shares (0.50, 0.30, 0.20) vs. (0.50, 0.30, 0.20): PSI = **0.0000**. Stable.
- Small change (0.50, 0.30, 0.20) vs. (0.45, 0.35, 0.20): PSI = **0.0130**. Stable.

Now the same idea in code. This is the core function you will put in `drift.py`:

```python
import math

def psi_from_shares(expected, actual):
    total = 0.0
    for e, a in zip(expected, actual):
        e = max(e, 0.0001)
        a = max(a, 0.0001)
        total += (a - e) * math.log(a / e)
    return total

print(round(psi_from_shares([0.5, 0.3, 0.2], [0.2, 0.3, 0.5]), 4))
print(round(psi_from_shares([0.5, 0.3, 0.2], [0.45, 0.35, 0.2]), 4))
```

Line by line:

- `zip(expected, actual)` pairs the bins: first with first, second with second.
- `max(e, 0.0001)` protects against zero. `math.log(0)` is an error, and dividing by zero is an error. If a bin is empty, we treat its share as a tiny number, 0.0001.
- The loop adds each bin's term to `total`.

Expected output:

```text
0.5498
0.013
```

These values match the hand calculation. Good — the code and the math agree.

## 3. Your turn

Work in `project/src/churn_platform/drift.py`. Replace the TODO stubs. Write the code yourself; use the worked example as a guide.

**Step 1.** Write `psi_from_shares(expected, actual)` as in the worked example. Test it with the two print lines above. Your output must be `0.5498` and `0.013`.

Run after this step: run the file or the prints in Python and compare the numbers exactly.

**Step 2.** Write `shares(values, edges)`. It takes a list of numbers and bin edges, and returns the share in each bin. Edges `[50, 80]` means 3 bins: up to 50, over 50 up to 80, over 80.

Test it:

```python
old = [20, 30, 40, 50, 60, 70, 80, 90, 100, 110]
print(shares(old, [50, 80]))
```

Expected output: `[0.4, 0.3, 0.3]`. Check by hand: 4 values are 50 or below, 3 are over 50 up to 80, 3 are over 80. Shares: 0.4, 0.3, 0.3. Correct.

**Step 3.** Write `psi(reference_values, current_values, edges)` that uses `shares` and `psi_from_shares`. Test with a small change and a big change:

```python
old = [20, 30, 40, 50, 60, 70, 80, 90, 100, 110]
new_small = [30, 40, 50, 60, 70, 80, 90, 100, 110, 120]
new_big = [50, 60, 70, 80, 90, 100, 110, 120, 130, 140]
print(round(psi(old, new_small, [50, 80]), 4))
print(round(psi(old, new_big, [50, 80]), 4))
```

Expected output:

```text
0.0575
0.6238
```

**Step 4.** Write `drift_level(psi_value)` that returns `"stable"` below 0.10, `"watch"` from 0.10 to below 0.25, and `"alert"` at 0.25 and above. Test: `drift_level(0.0575)` returns `"stable"`, and `drift_level(0.6238)` returns `"alert"`.

**Step 5.** Connect it to your project. In `drift.py`, add a function `check_feature(reference_df, current_df, column, edges)` that computes PSI for one column of your churn data and returns the PSI and the level. Then run it on `monthly_charges` with edges `[50, 80]`, using your training data as reference and your test data as current. Print the result. The two sets come from the same file, so PSI should be small. That is expected and correct.

**Step 6.** In `project/notes/day26.md`, write: data drift vs. concept drift with one churn example each, the PSI thresholds, and what your team should do at each level (stable / watch / alert).

## 4. Check yourself

- `psi_from_shares` prints `0.5498` and `0.013`.
- `shares(old, [50, 80])` prints `[0.4, 0.3, 0.3]`.
- `psi` prints `0.0575` for the small change and `0.6238` for the big change.
- `drift_level` returns `"stable"` and `"alert"` for those values.
- The check on real churn data runs and prints a small PSI.
- From the `project/` folder, run: `python checks/run_checks.py --week 4`

## 5. Hint

<details>
<summary>Hint: PSI is huge or Python raises a math error</summary>

A math error usually means a share was 0 and you took `math.log(0)` or divided by 0. Add the `max(share, 0.0001)` protection. A huge PSI with correct code usually means one bin became empty or nearly empty — that is real drift, or your bins are badly chosen for the data. Print the shares to see which bin changed.
</details>

Full solution: see [../../solutions/answers.md](../../solutions/answers.md).

## 6. Say it simply

"I monitor drift with PSI: I compare feature shares in reference and current data, and I alert when PSI passes 0.25, because the model may no longer match the real world."

## Done when

- [ ] I can explain data drift and concept drift with churn examples.
- [ ] `src/churn_platform/drift.py` has `psi_from_shares`, `shares`, `psi`, and `drift_level`.
- [ ] All test values match: 0.5498, 0.013, 0.0575, 0.6238.
- [ ] The check runs on real churn data.
- [ ] `notes/day26.md` is written.
