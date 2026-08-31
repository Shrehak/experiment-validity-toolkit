"""Power analysis utilities for proportion-based A/B tests."""
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize

def required_sample_size(p1, p2, alpha=0.05, power=0.80):
    """Required sample size PER GROUP to detect a difference between two proportions."""
    effect_size = proportion_effectsize(p1, p2)
    analysis = NormalIndPower()
    n = analysis.solve_power(effect_size=effect_size, alpha=alpha, power=power, ratio=1.0, alternative='two-sided')
    return n, effect_size

def achieved_power(p1, p2, n_per_group, alpha=0.05):
    """Power actually achieved given a sample size already collected."""
    effect_size = proportion_effectsize(p1, p2)
    analysis = NormalIndPower()
    return analysis.solve_power(effect_size=effect_size, alpha=alpha, power=None, nobs1=n_per_group, ratio=1.0, alternative='two-sided')
