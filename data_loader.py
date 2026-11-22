import os
import pandas as pd
import yfinance as yf
from datasets import load_dataset

# Files will be saved in whatever folder code runs from
print("Saving files to:", os.getcwd())

# 1. ECB press conferences (HuggingFace) to CSV
# The dataset already contains the full speech text and the Q&A text (qa_full_text), so no scraping needed
print("--- 1. Downloading ECB press conferences ---")
df_ecb = load_dataset("brjoey/ecb-press-conferences", split="train").to_pandas()
df_ecb["date"] = pd.to_datetime(df_ecb["date"])
df_ecb.to_csv("ecb_press_conferences.csv", index=False)
print("Saved", len(df_ecb), "rows to ecb_press_conferences.csv")


# 2. Market data (yfinance) to CSV
print("--- 2. Downloading market data ---")
tickers = {"stoxx50": "^STOXX50E", "eurusd": "EURUSD=X"}
for name, ticker in tickers.items():
    px = yf.download(ticker, start="1997-12-01", end="2026-11-18", auto_adjust=True)
    px.columns = px.columns.get_level_values(0)    # flatten the two-level header
    px.to_csv(f"{name}.csv")


# 3. report on the text already in the dataset
print("\n--- 3. Quality report ---")
words = df_ecb["intro_full_text"].str.split().str.len()
print("missing intro text:         ", df_ecb["intro_full_text"].isna().sum())
print("short intros (<500 words):  ", (words < 500).sum())
print("monetary policy rows:       ", df_ecb["is_monetary_policy"].sum())
print("rows with Q&A:              ", df_ecb["has_qa"].sum())
print("rows with non-English text: ", df_ecb["has_non_english"].sum())
print()
print("info on the dataset: ^", df_ecb.info())
print()


# 4. Save the raw-text file for the rest of the project to JSON
cols = ["date", "url", "is_monetary_policy", "has_qa", "intro_full_text", "qa_full_text"]
df_ecb[cols].to_json("ecb_transcripts.json", orient="records", date_format="iso",
                     force_ascii=False, indent=2)
print("Saved ecb_transcripts.json")
