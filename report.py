"""Unified experiment validity & significance reporting pipeline.
Ties together SRM checking, power assessment, correct test selection,
and time-trend/novelty analysis into a single callable function."""
from srm_check import check_srm
from power_analysis import achieved_power
from test_selector import test_proportion, test_continuous
from novelty_check import novelty_check

def run_full_experiment_report(df, group_col="group", metric_col="converted",
                                 day_col=None, expected_split=0.5,
                                 true_baseline_rate=None, true_mde=None,
                                 metric_type="proportion", alpha=0.05):
    print("="*60)
    print("EXPERIMENT VALIDITY & SIGNIFICANCE REPORT")
    print("="*60)
    summary = {}

    print("\n[1/4] Sample Ratio Mismatch Check")
    n_groups = df[group_col].value_counts()
    n_c = n_groups.get("control", 0)
    n_t = n_groups.get("treatment", 0)
    srm_result = check_srm(n_c, n_t, expected_ratio=expected_split, alpha=0.01)
    print(f"  {srm_result['message']} (p={srm_result['p_value']:.6f})")
    summary["srm"] = srm_result

    if true_baseline_rate is not None and true_mde is not None and metric_type == "proportion":
        print("\n[2/4] Power Assessment")
        power = achieved_power(true_baseline_rate, true_baseline_rate + true_mde, min(n_c, n_t))
        print(f"  Achieved power: {power:.1%}")
        summary["achieved_power"] = power
    else:
        print("\n[2/4] Power Assessment: SKIPPED (no baseline_rate/mde provided)")

    print("\n[3/4] Significance Test")
    control = df[df[group_col] == "control"][metric_col]
    treatment = df[df[group_col] == "treatment"][metric_col]
    if metric_type == "proportion":
        result = test_proportion(control, treatment, alpha=alpha)
    else:
        result = test_continuous(control, treatment, alpha=alpha)
    print(f"  Test used: {result['test']} | p-value: {result['p_value']:.4f} | Significant: {result['significant']}")
    summary["significance_test"] = result

    if day_col is not None:
        print("\n[4/4] Novelty / Time-Trend Check")
        temp = df.dropna(subset=[day_col]).rename(columns={day_col: "day"})
        daily_table = novelty_check(temp, label="Report")
        summary["daily_lift_table"] = daily_table
    else:
        print("\n[4/4] Novelty Check: SKIPPED (no day_col provided)")

    print("\n" + "="*60)
    return summary
