import pandas as pd

scores = pd.read_parquet("data/processed/sentence_scores.parquet")

# net stance per sentence (one new column)
scores["net"] = scores["p_hawkish"] - scores["p_dovish"]

scores["is_hawk"] = (scores["p_hawkish"] > scores["p_dovish"]) & (scores["p_hawkish"] > scores["p_neutral"])
scores["is_dove"] = (scores["p_dovish"] > scores["p_hawkish"]) & (scores["p_dovish"] > scores["p_neutral"])

# one row per conference
features = scores.groupby("date").agg(
    n_sentences=("net", "count"),
    mean_net=("net", "mean"),
    std_net=("net", "std"),
    share_hawk=("is_hawk", "mean"),
    share_dove=("is_dove", "mean"),
).reset_index()

features["hawk_dove_share"] = features["share_hawk"] - features["share_dove"]
features["diff_mean_net"] = features["mean_net"].diff()
features["diff_hawk_dove_share"] = features["hawk_dove_share"].diff()

print(features.shape)
print(features["n_sentences"].describe())
print(features.head())

features.to_parquet("data/processed/features.parquet", index=False)
