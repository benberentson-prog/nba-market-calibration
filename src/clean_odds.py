import pandas as pd
from odds import american_to_implied, remove_vig

RAW = "data/odds_raw.csv"


def inspect():
    """Look at the data before trusting it."""
    df = pd.read_csv(RAW)
    print("COLUMNS:", df.columns.tolist())
    print(df.head())
    print("Shape:", df.shape)


def load_odds():
    df = pd.read_csv(RAW)

    if "regular" in df.columns:  # regular season only
        df = df[df["regular"] == True]

    df = df.rename(columns={
        "away": "away_team",
        "home": "home_team",
        "score_away": "away_pts",
        "score_home": "home_pts",
        "moneyline_away": "away_ml",
        "moneyline_home": "home_ml",
    })
    df = df[["season", "date", "away_team", "home_team",
             "away_pts", "home_pts", "away_ml", "home_ml"]].copy()

    df["date"] = pd.to_datetime(df["date"])
    for col in ["away_pts", "home_pts", "away_ml", "home_ml"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Real moneylines are never between -100 and +100
    df = df[(df["home_ml"].abs() >= 100) & (df["away_ml"].abs() >= 100)]
    return df.dropna().reset_index(drop=True)


def add_probabilities(df):
    df["home_raw"] = df["home_ml"].apply(american_to_implied)
    df["away_raw"] = df["away_ml"].apply(american_to_implied)
    df["overround"] = df["home_raw"] + df["away_raw"]
    fair = df.apply(lambda r: remove_vig(r["home_raw"], r["away_raw"]), axis=1)
    df["home_fair"] = [f[0] for f in fair]
    df["home_win"] = (df["home_pts"] > df["away_pts"]).astype(int)
    return df


if __name__ == "__main__":
    inspect()

    df = add_probabilities(load_odds())
    bad = df[(df["overround"] < 1.0) | (df["overround"] > 1.10)]
    df = df.drop(bad.index)

    print(f"\nClean games: {len(df)}  (dropped {len(bad)} suspicious)")
    print(f"Seasons: {df['season'].min()} to {df['season'].max()}")
    print(f"Average vig: {(df['overround'].mean() - 1) * 100:.2f}%")
    print(f"Home win rate:      {df['home_win'].mean():.3f}")
    print(f"Avg home fair prob: {df['home_fair'].mean():.3f}")
    print("\nAverage overround by season:")
    print(df.groupby("season")["overround"].mean().round(4))

    df.to_csv("data/odds_clean.csv", index=False)
    print("\nSaved data/odds_clean.csv")
