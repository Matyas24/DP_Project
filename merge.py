import numpy as np
import pandas as pd


def build_table(market_file):
    features = pd.read_parquet("data/processed/features.parquet")
    market = pd.read_csv(f"data/processed/{market_file}", parse_dates=["Date"])

    features = features.sort_values("date")
    market = market.sort_values("Date")

    merged = pd.merge_asof(features, market, left_on="date", right_on="Date", direction="backward")
    # merge_asof -- makes merging on rows that arent exactly equal, merges on the closest row
    # direction -- picks the same date if exists otherwise picks the closest back in time

    return merged


stoxx_table = build_table("stoxx50_vol.csv")
eurusd_table = build_table("eurusd_vol.csv")

print(stoxx_table)


# columns model needs
need = ["realized_vol_past_22d", "realized_vol_fwd_5d", "diff_mean_net", "diff_hawk_dove_share"]

for name, file, out_file in [("stoxx", "stoxx50_vol.csv", "merged_stoxx.parquet"),
                             ("eurusd", "eurusd_vol.csv", "merged_eurusd.parquet")]:
    table = build_table(file)
    print("\n---", name, "---")
    print("rows after merge:", table.shape[0])      # must be 190

    table["gap_days"] = (table["date"] - table["Date"]).dt.days     # days between conference and matched trading day
    table = table[table["gap_days"] == 0]       # keep conferences that match a trading day exactly

    print("missing values:")        # which columns NaNs
    print(table[need].isna().sum())


    rows_before = len(table)
    table = table.dropna(subset=need).reset_index(drop=True)         # drop rows with a missing value in any needed column
    print("rows before --> after dropna:", rows_before, "-->", len(table))

    table.to_parquet(f"data/processed/{out_file}", index=False)      # save
    print("saved", out_file)
