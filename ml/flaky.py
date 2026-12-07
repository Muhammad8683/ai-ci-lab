import pandas as pd

df = pd.read_csv("ml/test_runs.csv").sort_values(["test", "run"])

# 1: 1/0 column for failed runs
df["fail"] = (df["result"] == "fail").astype(int)

# 2: flips per test = runs whose result differs from the previous run
flips = df.groupby("test")["fail"].apply(lambda s: int((s.diff().dropna() != 0).sum()))
runs = df.groupby("test")["run"].count()

# 3: flip rate = flips / (runs - 1), ranked
rate = (flips / (runs - 1)).sort_values(ascending=False)
print("Flip rate per test:")
for test, r in rate.items():
    print(f"  {test:24s} flips={flips[test]:2d}  rate={r:.2f}")

# 4: quarantine tests with rate >= 0.20
quarantine = [t for t, r in rate.items() if r >= 0.20]
with open("quarantine.txt", "w") as f:
    f.write("".join(t + "\n" for t in quarantine))
print(f"\nQuarantined: {quarantine}")
