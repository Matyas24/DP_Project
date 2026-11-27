import pandas as pd
import numpy as np
from pathlib import Path

df_ecb = pd.read_json("data/raw/ecb_transcripts.json")
df_stoxx = pd.read_csv("data/raw/stoxx50.csv")
df_eurusd = pd.read_csv("data/raw/eurusd.csv")

df_stoxx["Date"] = pd.to_datetime(df_stoxx["Date"])
df_eurusd["Date"] = pd.to_datetime(df_eurusd["Date"])

# report on the text already in the dataset df_ecb
after_start = df_ecb["date"] >= pd.Timestamp("2007-03-30")      # "date" in the ECB data
mp_after_start = after_start & df_ecb["is_monetary_policy"]     # both conditions must be True

print("\n--- Quality report ECB ---")
print(df_ecb.describe())
print()
words = df_ecb["intro_full_text"].str.split().str.len()
print("missing intro text:         ", df_ecb["intro_full_text"].isna().sum())
print("short intros (<500 words):  ", (words < 500).sum())
print("monetary policy rows:       ", df_ecb["is_monetary_policy"].sum())
print("monetary policy after 07:   ", mp_after_start.sum())
print("rows with Q&A:              ", df_ecb["has_qa"].sum())
print("info on the dataset: ")
df_ecb.info()
print()

print("\n--- Quality report STOXX ---")
print(df_stoxx.describe())
print()
df_stoxx.info()
print()

print("\n--- Quality report EURUSD ---")
print(df_eurusd.describe())
print()
df_eurusd.info()
print()


def add_volatility(df):
    out = df.sort_values("Date").reset_index(drop=True).copy()
    out["log_return"] = np.log(out["Close"]).diff()
    out["parkinson_vol"] = np.sqrt((1/(4*np.log(2)))*(np.log(out["High"]/out["Low"]))**2)
    out["realized_vol_fwd_5d"] = np.sqrt((out["log_return"] ** 2).rolling(5).mean()).shift(-5)
    out["realized_vol_past_5d"] = np.sqrt((out["log_return"] ** 2).rolling(5).mean())
    out["realized_vol_past_22d"] = np.sqrt((out["log_return"] ** 2).rolling(22).mean())

    return out

def show_extremes(df, col, n=3):
    cols = ["Date", "Open", "High", "Low", "Close", col]
    print("\n--- LARGEST", col, "---")
    for i in df[col].nlargest(n).index:
        print(df.loc[i - 1 : i + 1, cols], "\n")      # the row itself, plus one before and one after

    print("\n--- SMALLEST", col, "---")
    for i in df[col].nsmallest(n).index:
        print(df.loc[i - 1 : i + 1, cols], "\n")


def show_flat_days(df):     # find days where high price = low price, probably non trading days
    flat = df[df["High"] == df["Low"]].copy()
    flat["weekday"] = flat["Date"].dt.day_name()
    print(f"\nrows with High == Low: {len(flat)}")
    print(flat[["Date", "weekday", "Open", "High", "Low", "Close", "Volume"]])


def clean_prices(df, kind):
    out = df.sort_values("Date").reset_index(drop=True).copy()
    rows_before = len(out)

    #  days where high equals low - closed market or stale data
    flat = out["High"] == out["Low"]
    out = out[~flat].reset_index(drop=True)
    print(kind, "flat rows dropped: ", flat.sum())

    if kind == "eurusd":
        #  glitch rows - a huge move that is immediately reversed the next day
        ret = np.log(out["Close"]).diff()
        big = ret.abs() > 0.04                          # moves over 4% are very rare in eurusd
        glitch = big & big.shift(-1, fill_value=False)  # big today AND big tomorrow
        out = out[~glitch].reset_index(drop=True)
        print(kind, "glitch rows dropped: ", glitch.sum())

        # wrong low or high, the daily range is impossibly large
        day_range = np.log(out["High"] / out["Low"])
        bad_range = day_range > 0.05
        out.loc[bad_range, ["High", "Low"]] = np.nan    # keep the row, only remove the bad prices
        print(kind, "bad high/low set to NaN:", bad_range.sum())

    print(kind, "rows before --> after:", rows_before, "-->", len(out))

    return out


RAW = Path("data/raw")
OUT = Path("data/processed")
OUT.mkdir(parents=True, exist_ok=True)
results = {}
for name in ["stoxx50", "eurusd"]:
    df = pd.read_csv(RAW / f"{name}.csv", parse_dates=["Date"])
    df = clean_prices(df, name)
    df = add_volatility(df)
    df.to_csv(OUT / f"{name}_vol.csv", index=False)
    results[name] = df
    print(name)
    print(df[["log_return", "parkinson_vol", "realized_vol_fwd_5d", "realized_vol_past_5d", "realized_vol_past_22d"]].describe())


df_stoxx_vol = results["stoxx50"]
df_eurusd_vol = results["eurusd"]
