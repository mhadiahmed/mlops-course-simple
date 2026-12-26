"""Measure data drift with PSI. Completed on Day 26.

Drift means: new data looks different from training data.
PSI is one number that measures how different two distributions are.
Small PSI = similar. Large PSI = different. Investigate.
"""


def shares(values, edges):
    """Return the share of values in each bin defined by edges."""
    # TODO (Day 26)
    raise NotImplementedError("Complete shares on Day 26")


def psi_from_shares(expected_shares, actual_shares):
    """Return PSI from two lists of shares."""
    # TODO (Day 26)
    raise NotImplementedError("Complete psi_from_shares on Day 26")


def psi(expected, actual, edges):
    """Return PSI between expected and actual values, using edges."""
    # TODO (Day 26)
    raise NotImplementedError("Complete psi on Day 26")


def drift_level(psi_value):
    """Return 'stable', 'watch', or 'alert' for a PSI value."""
    # TODO (Day 26): stable < 0.10, watch < 0.25, else alert.
    raise NotImplementedError("Complete drift_level on Day 26")


def population_stability_index(expected, actual, bins=10):
    """Return PSI with bins built from the expected values.

    The self-check script uses this function.
    """
    # TODO (Day 26): build quantile bins from expected, then use psi().
    raise NotImplementedError("Complete population_stability_index on Day 26")
