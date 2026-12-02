import os

print("Running from:", os.getcwd())
print("Should end in : nba-market-calibration\n")

for path in ["data/odds_raw.csv", "src/odds.py", "src/clean_odds.py"]:
    status = "FOUND" if os.path.exists(path) else "MISSING"
    print(f"{status:8} {path}")

if os.path.isdir("data"):
    print("\nEverything in data/:", os.listdir("data"))

