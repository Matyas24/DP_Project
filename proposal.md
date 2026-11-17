Luxury watches are unusual assets: owners can enjoy wearing them while holding them as an investment. Before judging them as investments, one needs to understand what drives their prices.

My research question is: “Do gradient boosting models predict luxury watch listing prices better than OLS once multiple brands are included, and which characteristics (age, condition, box and papers) drive the difference?”

I will combine a Kaggle watch-listing dataset (CSV, one brand) with additional one or two brands scraped from Chrono24 (HTML) (depending on the difficulty of scraping Chrono24) and exchange rates from an API (JSON) to convert all prices to one currency if needed. Using pandas, I will clean and merge these sources, harmonise brand and condition labels, handle missing values, and create features such as watch age. Prices are asking prices, not transaction prices.

I will first scrape the data needed from Chrono24 using playwright and cache so to not overload Chrono24. After that, I will estimate a hedonic pricing model with OLS as a baseline. Then I will learn scikit-learn and use it for train/test splits, cross-validation and gradient boosting, tuned on validation data only. Permutation importance will show which characteristics matter most, and I will compare my results with an existing Kaggle project as a sanity check (https://www.kaggle.com/datasets/vittoriohaardt/rolex-on-chrono24).

Expected output: a model comparison table (OLS vs gradient boosting, RMSE) and plots of predicted vs actual prices and feature importance. Code will be reproducible and shared via GitHub.
