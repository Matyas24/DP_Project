**Date of Entry: 17.11.2026**

*Worked on*
- uploaded proposal
- first version of Chrono24_scraper

*Problems*
- CloudFlare 

*Learned*
- playwright
- hashing files
- saving files to local directory with hash
- gitignore
- using cache to not overload chrono24 if already scraped once

*Resources*
- Github
- ClaudeAI (understanding the logic of new topics)


**Date of Entry: 18.11.2026**

*Worked on*
- tried going around CloudFlare
- tried to improve fetch and sync_playwright functions
- tried using changing proxies which worked at first and then crashed

*Problems*
- CLOUDFLARE
- found it super hard to go around
- tried for 4 hours to fix it, didnt work

*Learned*
- CloudFlare is very diffcult to fight
- learned about playwright Stealth 
- learned about changing proxies and how to implement them
- even tried pasting my cookie license from normal browser (claude idea), did not work

*Resources*
- GitHub
- ClaudeAI


**Date of Entry: 18.11.2026**

*Worked on*
- new project idea
- after discussing my last issues at class, I decided to change my topic due to CloudFlare
- came up with new Project


**Date of Entry: 20.11.2026**

*Worked on*
- getting datasets with speeches from ECB
- found HuggingFace csv 
- making a JSON for the rest of the project
- updated gitignore to fit the new project

*Problems*
- spent 2 hours trying to build scraper to read the ecb links to speeches
- I then found out the huggingface already has all the text in the csv. Initially I saw only the links on HuggingFace website but I did not check myself when downloading the csv. Stupid mistake...

*Learned*
- check datasets immediately after downloading
- yfinance library, very powerful
- JSON file structure
- os command to save everything from the code to the working directory
- .items() for dictionaries

*Resources*
- HuggingFace


**Date of Entry: 21.11.2026**

*Worked on*
- finbert, roberta implementation
- loading the models from huggingface

*Problems*
- I realised finbert is not really that good at analysing monetary policy texts and sensing the dovish/hawkish sentiments
- ...It is better for analysing financial texts aimed at companies
- I found a model, trained on ecb statements, that after testing looks more promising

*Learned*
- huggingface workflow
- how models evaluating a text sentiment work

*Resources*
- huggingface


**Date of Entry: 22.11.2026**

*Worked on*
- volatility.py
- calculated volatilities of EURUSD and STOXX

*Problems*
- glitched data in eurusd and stoxx
- had to clean the datasets

*Learned*
- improved my cleaning data skills
- parkinson volatility formula

*Resources*
- Notebook from DP


**Date of Entry: 23.11. 2026**

*Worked on*
- merge.py
- features.py
- sentiment.py
- merging the sentiment features with the market data

*Problems*
- the statements are way longer than the 512 tokens the model can read
- the model finds the hawkish sentences worse than the dovish ones

*Learned*
- tokens and the 512 token limit, scoring sentence by sentence
- parquet file, saving the scores so the model does not have to run again
- merge_asof and the gap days check

*Resources*
- huggingface
- ClaudeAI


**Date of Entry: 24.11.2026**

*Worked on*
- model.py
- forecasting with an expanding window (OLS), rmse and mae
- Diebold-Mariano test and Clark-West test
- gradient boosting as a second model

*Problems*
- a lot of errors, mixed up variable names (ols/model, T/t) and a stray .stats
- the p values of DM and CW were very different, I did not understand why
- gradient boosting baseline worse than the OLS baseline

*Learned*
- expanding window out of sample, so there is no look-ahead
- DM is two sided, CW is one sided and made for nested models
- GradientBoostingRegressor arguments (n_estimators, learning_rate, max_depth)

*Resources*
- scikit-learn documentation
- ClaudeAI

**Date of Entry: 28.11.2026**

*Worked on*
- regression.py (regression on the full sample)
- started the Jupyter notebook ecb_sentiment_volatility.ipynb
- put the pipeline in the notebook step by step: download, cleaning, volatility, sentiment, features, merge
- check if the model separates the 2008-09 cuts from the 2022-23 hikes

*Problems*
- JupyterLab error at the start, kernel did not work
- empty notebook file, had to delete it and make a new one
- scoring cell was broken (indentation, SCORES defined inside the if)

*Learned*
- RUN_DOWNLOAD and RUN_SCORING switches, so the notebook runs without downloading or scoring again
- notebook building from scratch

*Resources*
- JupyterLab
- ClaudeAI


**Date of Entry: 29.11.2026**

*Worked on*
- went through the whole notebook and wrote a sentence under every output
- result tables for the four combinations (STOXX/EURUSD, OLS/GB) and the export to results.xlsx
- first graphs: forecast vs actual, scatter, cumulative error, RMSE improvement

*Problems*
- p values showed NaN in the tables, two different column names in the dict (p_2sided and dm_p_2sided)
- .str.replace gave a regex problem in the bar chart

*Learned*
- several dataframes in one Excel file with pd.ExcelWriter
- subplots, barh, axvspan and np.cumsum in matplotlib
- cumulative squared error plot shows when a model loses, not only if it does

*Resources*
- matplotlib documentation
- ClaudeAI

**Date of Entry: 7.12.2026**

*Worked on*
- second check of the whole notebook, compared every claim with the output
- descriptions for each graph
- x axis of the RMSE graph (space on the right, more numbers)

*Problems*
- the GB line in the first graph was not labelled clearly

*Learned*
- set_xlim and set_xticks
- result of the project: no sentiment feature is significantly better than the baseline, the extra coefficients mostly add noise

*Resources*
- matplotlib documentation
- ClaudeAI


**Date of Entry: 8.12.2026**

*Worked on*
- project_description.md


**Date of Entry: 8.12.2026**

*Worked on*
- added the green line to the scatter plot after discussion in class due to the outlier biasing the regression's Beta
