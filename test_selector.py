"""Automatically selects and runs the correct significance test based on metric type and data shape."""
import numpy as np
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest

def test_proportion(control, treatment, alpha=0.05):
    count = np.array([treatment.sum(), control.sum()])
    nobs = np.array([len(treatment), len(control)])
    stat, p_value = proportions_ztest(count, nobs)
    control_rate, treatment_rate = control.mean(), treatment.mean()
    lift = treatment_rate - control_rate
    se = np.sqrt(control_rate*(1-control_rate)/len(control) + treatment_rate*(1-treatment_rate)/len(treatment))
    return {
        "test": "two-proportion z-test", "control_rate": control_rate, "treatment_rate": treatment_rate,
        "lift": lift, "ci_95": (lift - 1.96*se, lift + 1.96*se), "p_value": p_value,
        "significant": p_value < alpha
    }

def check_normality(control, treatment, alpha=0.05):
    c_sample = control.sample(min(len(control), 4999), random_state=1)
    t_sample = treatment.sample(min(len(treatment), 4999), random_state=1)
    _, p_c = stats.shapiro(c_sample)
    _, p_t = stats.shapiro(t_sample)
    return (p_c > alpha) and (p_t > alpha)

def test_continuous(control, treatment, alpha=0.05):
    """Auto-selects Welch's t-test (normal-ish data) or Mann-Whitney U (skewed data)."""
    is_normal = check_normality(control, treatment)
    if is_normal:
        stat, p_value = stats.ttest_ind(treatment, control, equal_var=False)
        test_name = "Welch's t-test"
    else:
        stat, p_value = stats.mannwhitneyu(treatment, control, alternative="two-sided")
        test_name = "Mann-Whitney U"
    return {
        "test": test_name, "control_center": control.mean() if is_normal else control.median(),
        "treatment_center": treatment.mean() if is_normal else treatment.median(),
        "p_value": p_value, "significant": p_value < alpha
    }
