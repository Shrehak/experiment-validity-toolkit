# Experiment Validity Toolkit

Most of the A/B testing projects I looked at (including some of my own earlier attempts) basically just run a t-test and stop there. I wanted to actually check whether the experiment was set up correctly before trusting whatever the p-value says.

Everything here is tested on simulated data where I already know the true effect (since I planted it), so I can actually prove the checks work instead of just hoping they do. There's also a quick run against a real 588k-row marketing dataset at the end, mostly to sanity-check that the code doesn't fall apart outside of clean simulated data.

## The problem this is trying to solve

A p-value on its own tells you almost nothing about whether an experiment was run properly. It doesn't tell you if the sample was big enough to detect the effect you cared about. It doesn't tell you if someone peeked at the results every day and stopped as soon as it looked good. It doesn't catch a broken randomizer. It doesn't tell you if the effect was real for the first week and then quietly reversed. I wanted to build something that checks for all of that before I trust a "significant" result — mine or anyone else's.

## What's in here

- `power_analysis.py` — figures out how many users you actually need, and (more usefully) tells you how much power an experiment you already ran actually had
- `srm_check.py` — sample ratio mismatch check. If your control/treatment split looks off from what it should be, something's wrong upstream and none of your other numbers can be trusted
- `test_selector.py` — picks the right test automatically. Proportions get a z-test, continuous metrics get checked for normality first (Shapiro-Wilk) and routed to Welch's t-test or Mann-Whitney U depending on what it finds
- `novelty_check.py` — plots the daily effect instead of just the aggregate, because averages hide a lot
- `report.py` — glues all of the above into one function you can just call on a dataframe

## Things I actually found while building this

**A "big enough" sample wasn't.** I planted a 12% → 14% lift and figured 3,000 people per group would obviously be plenty. Turns out that only gets you 63.5% power — the real number needed is closer to 4,432 per group. I would not have guessed this was that far off without actually running the calculation.

**Peeking at results early is worse than I thought.** I simulated 1,000 experiments where there was NO real effect at all — control and treatment were identical. If you check the p-value every 50 users and stop the second it dips under 0.05, you get a false positive 36.3% of the time. Not 5%. Checking once, at the end, gets you the correct ~5%. This is the classic thing everyone says not to do, but seeing the actual number (7x inflation) made it click for me in a way just reading about it didn't.

**Testing a bunch of metrics at once will burn you eventually.** I ran 6 metrics on one simulated experiment, where only 1 had a real effect and the other 5 were pure noise. Without correcting for multiple comparisons, both the real metric AND one of the fake ones came back "significant." Applying a Benjamini-Hochberg correction cleaned it up — kept the real one, dropped the fake one. Took me a few tries with different random seeds to actually get a case where this happened, which honestly says something about how these random false positives work — they don't show up every single time, which is exactly why they're dangerous.

**An aggregate result can hide a effect that's already reversed.** I built a version where the treatment effect starts strong and decays over the first week, then goes slightly negative in week two. The full-experiment p-value still said "significant, ship it" (p=0.0004). But if you'd actually looked at the day-by-day breakdown, you'd have seen it flip negative by day 8. That one bothered me a bit, honestly — it's a very realistic way to accidentally ship something that's already stopped working by the time you look at the "final" numbers.

**Skewed data needs way more samples than you'd think.** Revenue-type data is usually right-skewed (most people spend a little, a few spend a lot). I ran a similar-sized relative lift on skewed data as I did on the proportion tests, and it came back not significant — even though the underlying effect was comparable in size. High variance eats into your power a lot faster than intuition suggests.

## Running it on deliberately messy data

I didn't want to only test this on clean simulated numbers, so I built a version of the dataset with real problems baked in on purpose: 50 duplicate rows, 80 missing timestamps, some outlier revenue values, and a handful of users who somehow ended up counted in both groups.

Here's what I did about each one:
- Dropped duplicates, kept whichever row showed up first
- Missing timestamps got excluded only from the day-by-day check (since that one specifically needs a valid day), but kept everywhere else
- Used IQR to catch outliers instead of picking some arbitrary cutoff — caught more of them than a fixed threshold would have (16 vs 4)
- The group-contamination issue — users in both groups — I could NOT actually detect from this data alone. You'd need a separate log of original assignments to catch that. I'm leaving this as an honest limitation rather than pretending the toolkit caught something it didn't.

One thing that came out of running the toolkit on this cleaned data that I didn't expect going in: conversion rate was clearly significant (p<0.0001), but revenue-per-converter wasn't (p=0.127). Meaning the treatment got more people to convert, but didn't make each purchase bigger. If I'd only looked at total revenue as one blended number, I'd have missed that this was purely a volume effect, not a value effect.

## Real dataset check

Ran the whole thing against the [Marketing A/B Testing dataset on Kaggle](https://www.kaggle.com/datasets/faviovaz/marketing-ab-testing) — 588k rows, real ad-exposure data. Wanted to make sure this wasn't just something that works on toy data. Both the proportion check (conversion) and the continuous check (total ads shown, which correctly got routed to Mann-Whitney since it's skewed) ran fine and gave clean results. Worth noting this dataset has a genuinely lopsided ~96/4 split by design (most users see the actual ad, a small holdout sees a PSA), so the SRM check here is really about confirming that split is *stable*, not that it's 50/50.

## How to use it

```python
from report import run_full_experiment_report

summary = run_full_experiment_report(
    df,
    metric_col="converted",
    day_col="day",               # optional, turns on the daily trend check
    true_baseline_rate=0.12,     # optional, turns on power estimation
    true_mde=0.02,
    metric_type="proportion"     # or "continuous"
)
```

## Built with

Python, NumPy, pandas, SciPy, statsmodels, matplotlib.

## What I'd add if I had more time

Proper sequential testing (alpha-spending boundaries) instead of just showing why naive peeking is bad — right now this repo demonstrates the problem but doesn't implement the actual fix. Also want to add a segment-level check at some point, since right now everything's analyzed at the whole-population level and real effects sometimes only show up (or hide) within specific user segments.
