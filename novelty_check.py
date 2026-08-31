"""Checks whether a treatment effect is stable over time, or drifting
(novelty effect fading, or a slow-building effect) — a pattern an
aggregate significance test alone cannot reveal."""
import pandas as pd
import matplotlib.pyplot as plt

def novelty_check(df, label="", plot=True):
    """
    df must have columns: 'day', 'group' ('control'/'treatment'), 'converted'.
    Returns the daily lift table; optionally plots daily rates and lift.
    """
    daily = df.groupby(["day", "group"])["converted"].mean().unstack()
    daily["lift"] = daily["treatment"] - daily["control"]
    overall_lift = df[df.group=="treatment"]["converted"].mean() - df[df.group=="control"]["converted"].mean()

    if plot:
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        axes[0].plot(daily.index, daily["control"], marker="o", label="Control")
        axes[0].plot(daily.index, daily["treatment"], marker="o", label="Treatment")
        axes[0].set_title(f"Daily Conversion Rate — {label}")
        axes[0].set_xlabel("Day"); axes[0].set_ylabel("Conversion Rate")
        axes[0].legend(); axes[0].grid(alpha=0.3)

        axes[1].bar(daily.index, daily["lift"], alpha=0.6, label="Daily lift")
        axes[1].axhline(overall_lift, color="red", linestyle="--", label=f"Overall lift ({overall_lift:+.4f})")
        axes[1].axhline(0, color="black", linewidth=0.8)
        axes[1].set_title(f"Daily Lift — {label}")
        axes[1].set_xlabel("Day"); axes[1].set_ylabel("Lift")
        axes[1].legend(); axes[1].grid(alpha=0.3)
        plt.tight_layout(); plt.show()

    return daily
