import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import GradientBoostingRegressor
from scipy import stats


def rmse(actual, pred):
    error = actual - pred
    result = np.sqrt(np.mean(error**2))
    return result

def mae(actual, pred):
    error = actual - pred
    result = np.mean(np.abs(error))
    return result

def expanding_forecast(table, columns, N, model="ols"):      # predict on expanding window
    predictions = []
    for i in range(N, len(table)):
        train_slice = table[:i]
        test_slice = table[i:i+1]   # make the test sample the next one after the train sample, [i:i+1] because Df expected not Series
        X_train = train_slice[columns]
        Y_train = train_slice[target]

        if model.lower() == "ols":
            reg = LinearRegression()
        elif model.lower() == "gb":
            reg = GradientBoostingRegressor(n_estimators=100, learning_rate=0.05, max_depth=2, random_state=0)
        else:
            raise ValueError("model must be 'ols' or 'gb'")     # stops with a clear message if the name is misspelled

        reg.fit(X_train, Y_train)                               # same three lines for both models
        pred = reg.predict(test_slice[columns])
        predictions.append(pred[0])

    return np.array(predictions)


def dm_test(actual, pred_base, pred_other):     # Diebold-Mariano out of sample test, stats testing the diff in errors
    error_base = actual - pred_base
    error_other = actual - pred_other
    d = error_base**2 - error_other**2
    T = len(d)
    dm = np.mean(d)/(np.std(d, ddof=1)/np.sqrt(T))
    p_value = 2 * stats.t.sf(abs(dm), T - 1)    # two sided

    return dm, round(p_value, 3)

def cw_test(actual, pred_base, pred_other):     # Clark-West test for nested models, positive cw = the bigger model adds information
    error_base = actual - pred_base
    error_other = actual - pred_other
    adjustment = (pred_base - pred_other) ** 2                  # noise from the extra parameters, added back
    d = error_base**2 - (error_other**2 - adjustment)
    T = len(d)
    cw = np.mean(d) / (np.std(d, ddof=1) / np.sqrt(T))  # one sided
    p_value = stats.t.sf(cw, T - 1)

    return cw, round(p_value, 3)

target = "realized_vol_fwd_5d"
base_cols = ['realized_vol_past_5d', 'realized_vol_past_22d', 'parkinson_vol']
sent_cols = ['realized_vol_past_5d', 'realized_vol_past_22d', 'parkinson_vol',
            'mean_net', 'std_net', 'hawk_dove_share', 'diff_mean_net', 'diff_hawk_dove_share']
features_to_test = ["mean_net", "std_net", "hawk_dove_share", "diff_mean_net", "diff_hawk_dove_share"]

def compare_models(file, N=100, model="ols"):

    table = pd.read_parquet(f"data/processed/{file}")
    table = table.sort_values("date").reset_index(drop=True)

    preds_sent = expanding_forecast(table, sent_cols, N, model)
    preds_base = expanding_forecast(table, base_cols, N, model)
    actual_values = table[target].iloc[N:].values

    # first row = the baseline, the other rows are compared with it
    rows = [{"model": f"{model.upper()} baseline",
             "RMSE": rmse(actual_values, preds_base),
             "MAE": mae(actual_values, preds_base)}]

    for feature in features_to_test:
        cols = base_cols + [feature]     # baseline predictors plus ONE sentiment feature
        preds_one = expanding_forecast(table, cols, N, model)
        dm, p_value = dm_test(actual_values, preds_base, preds_one)
        cw, cw_p_value = cw_test(actual_values, preds_base, preds_one)
        rows.append({"model": "baseline + " + feature,
                     "RMSE": rmse(actual_values, preds_one),
                     "MAE": mae(actual_values, preds_one),
                     "dm": dm,
                     "p_value": p_value,
                     "cw": cw,
                     "cw_p_value": cw_p_value})

    # the model with all five sentiment features at once
    dm, p_value = dm_test(actual_values, preds_base, preds_sent)
    cw, cw_p_value = cw_test(actual_values, preds_base, preds_sent)
    rows.append({"model": "baseline + all sentiment",
                 "RMSE": rmse(actual_values, preds_sent),
                 "MAE": mae(actual_values, preds_sent),
                 "dm": dm,
                 "p_value": p_value,
                 "cw": cw,
                 "cw_p_value": cw_p_value})

    single_results = pd.DataFrame(rows)

    base_rmse = rmse(actual_values, preds_base)
    single_results["RMSE_improvement_%"] = (1 - single_results["RMSE"] / base_rmse) * 100   # positive -- better than baseline

    return single_results


stoxx_ols = compare_models("merged_stoxx.parquet")  # no sentiment feature produced a forecast that is significantly better than the baseline
                                                    # even after using cw test, p_values dont support the sentiments' added value
stoxx_gb = compare_models("merged_stoxx.parquet", model="gb") # gb baseline turned out to be worse than ols baseline although diff_hawk_dove_share seems to have some positive effect on the gb prediction
eurusd_ols = compare_models("merged_eurusd.parquet") # only diff_hawk_dove_share seems to have a positive effect on the RMSE but is not significant
eurusd_gb = compare_models("merged_eurusd.parquet", model="gb") # gb worse than ols baseline

print("Stoxx", stoxx_ols)
print()
print("Stoxx_GB", stoxx_gb)
print()
print()
print("eurusd", eurusd_ols)
print()
print("eurusd_gb", eurusd_gb)

with pd.ExcelWriter("data/results.xlsx") as writer:
    stoxx_ols.round(7).to_excel(writer, sheet_name="STOXX_OLS", index=False)
    stoxx_gb.round(7).to_excel(writer, sheet_name="STOXX_GB", index=False)
    eurusd_ols.round(7).to_excel(writer, sheet_name="EURUSD_OLS", index=False)
    eurusd_gb.round(7).to_excel(writer, sheet_name="EURUSD_GB", index=False)
