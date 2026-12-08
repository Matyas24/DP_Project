import pandas as pd
import statsmodels.api as sm

table = pd.read_parquet("data/processed/merged_stoxx.parquet")
table = table.sort_values("date").reset_index(drop=True)
print("rows:", len(table))                                  # should be 187

target = "realized_vol_fwd_5d"
base_cols = ['realized_vol_past_5d', 'realized_vol_past_22d', 'parkinson_vol']
sent_cols = ['realized_vol_past_5d', 'realized_vol_past_22d', 'parkinson_vol',
             'mean_net', 'std_net', 'hawk_dove_share', 'diff_mean_net', 'diff_hawk_dove_share']

y = table[target]   # dependent variable

# baseline regression (past volatility only)
X_base = sm.add_constant(table[base_cols])                  # statsmodels has no intercept unless added
fit_base = sm.OLS(y, X_base).fit(cov_type="HC3")            # HC3 = standard errors for time series
print(fit_base.summary())

# regression with sentiment
X_sent = sm.add_constant(table[sent_cols])
fit_sent = sm.OLS(y, X_sent).fit(cov_type="HC3")
print(fit_sent.summary())

# are the five sentiment coefficients jointly zero?
hypothesis = "mean_net = 0, std_net = 0, hawk_dove_share = 0, diff_mean_net = 0, diff_hawk_dove_share = 0"
print(fit_sent.f_test(hypothesis))

# effect of a one standard deviation move in each sentiment feature
for col in sent_cols[3:]:       # the five sentiment columns
    print(col, fit_sent.params[col] * table[col].std())


# the regression shows no linear relationship of the sentiments with realized 5d fwd volatility (in-sample comparison)
