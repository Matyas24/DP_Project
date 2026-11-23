**Does ECB Press Conference Sentiment Improve Short-Term Volatility Forecasts?**

Central bank communication moves markets, but does its tone add information beyond past volatility? This project tests whether the hawkish or dovish tone of European Central Bank (ECB) press conferences improves short-term volatility forecasts for the Euro Stoxx 50, with EUR/USD as a robustness check, compared with a baseline using only historical data.

Transcripts of all 297 ECB press conferences since 1998 are stored as JSON. I keep the 190 monetary policy conferences from 2007 onward, the period covered by the Euro Stoxx 50 data, and split their introductory statements into sentences. A RoBERTa model fine-tuned on ECB text scores each sentence as hawkish, dovish or neutral. Scores are cached as Parquet and aggregated per meeting into three features: mean net stance, hawkish minus dovish share, and dispersion. These are merged with cleaned daily prices from Yahoo Finance. The target is realized volatility over the five trading days after each meeting.

I compare two baselines, OLS and gradient boosting on past volatility, with versions adding the sentiment features. Models are evaluated out-of-sample with an expanding window using RMSE, MAE and a Diebold-Mariano test, and results are exported to Excel. With only 190 meetings, the test sample is small, which I treat as a limitation.
