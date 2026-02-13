import numpy as np
import pandas as pd
from typing import List, Dict, Any, Union

def calculate_imr_stats(data: List[float]) -> Union[Dict[str, Any], None]:
    """
    Calculates statistics for I-MR chart.
    """
    if not data or len(data) < 2:
        return None

    values = np.array(data)
    n = len(values)

    # Calculate Mean
    mean = np.mean(values)

    # Calculate Moving Ranges
    # MR[i] = |x[i] - x[i-1]|
    # We will pad the first element with None or NaN for plotting alignment
    mr_diffs = np.abs(np.diff(values))
    mr_bar = np.mean(mr_diffs)

    # Constants for n=2
    d2 = 1.128
    D3 = 0
    D4 = 3.267

    # Estimate Sigma
    sigma = mr_bar / d2

    # I-Chart Control Limits
    ucl_i = mean + 3 * sigma
    lcl_i = mean - 3 * sigma

    # MR-Chart Control Limits
    ucl_mr = D4 * mr_bar
    lcl_mr = D3 * mr_bar

    return {
        "mean": float(mean),
        "mr_bar": float(mr_bar),
        "sigma": float(sigma),
        "ucl_i": float(ucl_i),
        "lcl_i": float(lcl_i),
        "ucl_mr": float(ucl_mr),
        "lcl_mr": float(lcl_mr),
        "mr_values": [None] + mr_diffs.tolist() # Align with data length
    }

def check_nelson_rules(data: List[float], mean: float, sigma: float, enabled_rules: List[int] = None) -> Dict[str, List[int]]:
    """
    Checks Nelson rules. Returns a dictionary where keys are rule numbers (e.g., "1", "2")
    and values are lists of indices (0-based) that violate the rule.
    """
    if enabled_rules is None:
        enabled_rules = [1, 2, 3, 4, 5, 6, 7, 8]

    # Ensure enabled_rules are integers
    enabled_rules = [int(r) for r in enabled_rules]

    violations = {str(r): [] for r in enabled_rules}
    values = np.array(data)
    n = len(values)

    upper_1s = mean + sigma
    lower_1s = mean - sigma
    upper_2s = mean + 2 * sigma
    lower_2s = mean - 2 * sigma
    upper_3s = mean + 3 * sigma
    lower_3s = mean - 3 * sigma

    for i in range(n):
        # Rule 1: One point > 3 sigmas from center line
        if 1 in enabled_rules:
            if values[i] > upper_3s or values[i] < lower_3s:
                violations["1"].append(i)

        # Rule 2: 9 points in a row on same side of center line
        if 2 in enabled_rules:
            if i >= 8:
                subset = values[i-8:i+1]
                if np.all(subset > mean) or np.all(subset < mean):
                    violations["2"].append(i)

        # Rule 3: 6 points in a row, all increasing or all decreasing
        if 3 in enabled_rules:
            if i >= 5:
                subset = values[i-5:i+1]
                diffs = np.diff(subset)
                # Check strict increase or decrease
                if np.all(diffs > 0) or np.all(diffs < 0):
                    violations["3"].append(i)

        # Rule 4: 14 points in a row, alternating up and down
        if 4 in enabled_rules:
            if i >= 13:
                subset = values[i-13:i+1]
                diffs = np.diff(subset)
                signs = np.sign(diffs)
                # Check if signs alternate
                alternating = True
                for j in range(1, len(signs)):
                    if signs[j] == signs[j-1] or signs[j] == 0: # 0 means no change, breaks alternation
                        alternating = False
                        break
                if alternating:
                    violations["4"].append(i)

        # Rule 5: 2 out of 3 points > 2 sigmas from center line (same side)
        if 5 in enabled_rules:
            if i >= 2:
                subset = values[i-2:i+1]
                # Check upper side: count points > upper_2s
                if np.sum(subset > upper_2s) >= 2:
                     violations["5"].append(i)
                # Check lower side: count points < lower_2s
                elif np.sum(subset < lower_2s) >= 2:
                     violations["5"].append(i)

        # Rule 6: 4 out of 5 points > 1 sigma from center line (same side)
        if 6 in enabled_rules:
            if i >= 4:
                subset = values[i-4:i+1]
                if np.sum(subset > upper_1s) >= 4:
                    violations["6"].append(i)
                elif np.sum(subset < lower_1s) >= 4:
                    violations["6"].append(i)

        # Rule 7: 15 points in a row within 1 sigma of center line (either side)
        if 7 in enabled_rules:
            if i >= 14:
                subset = values[i-14:i+1]
                if np.all((subset < upper_1s) & (subset > lower_1s)):
                    violations["7"].append(i)

        # Rule 8: 8 points in a row > 1 sigma from center line (either side)
        if 8 in enabled_rules:
            if i >= 7:
                subset = values[i-7:i+1]
                if np.all((subset > upper_1s) | (subset < lower_1s)):
                    violations["8"].append(i)

    return violations
