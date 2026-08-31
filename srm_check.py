"""Sample Ratio Mismatch detection — flags broken randomization before trusting any result."""
from scipy.stats import chisquare

def check_srm(n_control, n_treatment, expected_ratio=0.5, alpha=0.01):
    """
    Uses alpha=0.01 (stricter than the usual 0.05) since SRM checks should be
    conservative: false alarms are costly to chase, but a real SRM invalidates
    every downstream result if missed.
    """
    total = n_control + n_treatment
    expected_control = total * expected_ratio
    expected_treatment = total * (1 - expected_ratio)
    chi2_stat, p_value = chisquare(f_obs=[n_control, n_treatment], f_exp=[expected_control, expected_treatment])
    srm_detected = p_value < alpha
    return {
        "chi2_stat": chi2_stat,
        "p_value": p_value,
        "srm_detected": srm_detected,
        "message": "SRM DETECTED - do not trust results" if srm_detected else "No SRM detected"
    }
