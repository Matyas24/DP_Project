**Does ECB Press Conference Sentiment Improve Short-Term Volatility Forecasts?**

Central bank communication moves markets, but does its tone add information beyond past volatility? This project tests whether the sentiment of European Central Bank press conferences improves short-term volatility forecasts for the Euro Stoxx 50 and the EUR/USD exchange rate, compared to a baseline that only uses historical data.

The press conference statements will be collected as JSON files and scored with FinBERT, a pre-trained language model for financial text. This gives a positive/neutral/negative sentiment measure for each meeting. The scores will be saved as Parquet files so the model does not have to be rerun every time, and then merged with daily price data from Yahoo Finance (yfinance).

For the forecasting part, I will start with two baseline models: an OLS regression of future volatility on past volatility, and a gradient boosting model that uses the same inputs. Then I will add the sentiment score to both models and check whether the forecasts get better. All models will be evaluated out-of-sample with an expanding window, using RMSE and MAE, and a Diebold-Mariano test to see if the differences are significant.
