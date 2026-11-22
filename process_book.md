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


**Date of Entry: 22.11. 2026**

*Worked on*
- volatility.py
- calculated volatilities of EURUSD and STOXX

*Problems*
- glitched data in eurusd and stoxx
- had to clean the datasets

*Learned*
- improved my cleaning data skills
- parkinson volatility formula
