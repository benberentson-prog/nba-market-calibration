from math import erf, sqrt

def american_to_implied(odds):
    """Convert American odds to implied probability (include the vig)."""
    if odds <0:
        return -odds / (-odds +100)
    return 100/(odds+100)

def remove_vig(p_home, p_away):
    """Normalize two implied probabilities so they sum to 1."""
    total = p_home + p_away
    return p_home / total, p_away / total

def vig_percent (p_home, p_away):
    """How much the book is taking (the overround), in percent ."""
    return (p_home + p_away - 1) * 100

def normal_cdf(x):
    return .5 * (1 + erf(x / sqrt(2)))

def spread_to_win_prob(home_spread, sd=12):
    """home_spread = -6.5 means home favored by 6.5."""
    return normal_cdf(-home_spread / sd)

if __name__ == "__main__":
    assert round(american_to_implied(-200), 4) == .6667
    assert round(american_to_implied(170),4) == .3704
    ph, pa = american_to_implied(-200), american_to_implied(170)
    fair_h, fair_a = remove_vig(ph,pa)
    print(f"Raw: {ph:.3f} / {pa:.3f} (vig {vig_percent(ph, pa):.2f}%)")
    print(f"No-vig: {fair_h:.3f} / {fair_a:.3f}")
    print(f"-6.5 spread -> {spread_to_win_prob(-6.5):.3f} win prob")
    print("All tests passed.")

