# Zippto Night Owl | India AI Open
[Open the live dashboard](https://zippto-night-owl-fuzopu8ptzxz2f9ft5bal7.streamlit.app/)

Zippto tested free night delivery across four cities. This analysis covers 16 weeks of orders and eight weeks of randomised pricing.
Night delivery lost ₹21.52 per order after store costs. The waiver increased order frequency but reduced night contribution before fixed costs by ₹12.48 per assigned customer.
Hold expansion, restore fees in a controlled test and pilot reduced coverage where losses are concentrated.

[Full report](report/Zippto_Report.pdf) · [CFO memo](report/CFO_Memo.pdf) · [12 answers with SQL](report/answers.csv) · [Queries](answers.sql)

## Open the dashboard

**Windows shortcut** — Extract the project first. Double-click Start_Zippto.bat to launch app.py. It creates a local virtual environment and installs dependencies if missing. The first launch needs Python and internet access. Press Ctrl+C in its terminal to stop.

**Manual setup**

Use Python 3.12. Extract the ZIP and open a terminal inside the folder containing app.py. On Windows Command Prompt run

```bat
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

The app reads aggregate results in report/. No key or raw data is needed for viewing. On macOS/Linux use python3 and .venv/bin/python. For Streamlit Community Cloud select this repo, main, app.py at the root and Python 3.12. Keep report/ in Git. Verify public access in a signed-out browser.

## Rebuild and verify

In the same directory, after installing dependencies, use

```bat
.venv\Scripts\python.exe analyze.py
.venv\Scripts\python.exe verify.py
.venv\Scripts\python.exe test_data.py
.venv\Scripts\python.exe test_app.py
```

[Official Zippto v1.1 ZIP](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip). prepare.py fetches and checks the archive on first run. If offline, place the original archive here as zippto.zip first. A populated data/ folder is reused. Keep it private. Run from a clean checkout for a fresh download. Restart Streamlit after regenerating tables.

- prepare.py normalises timestamps and dimensions, validates duplicated IDs, attaches refunds and calculates costs. Night is [00:00, 04:00) IST. Launch is 28 September 2026 IST.
- analyze.py loads the cleaned tables into SQLite in memory, executes answers.sql and generates the CSVs. SQL depends on those prepared tables. The PDFs are editorial snapshots of v1.1.
- report/Zippto_Report.pdf covers M1–M4, M6 and M7. CFO_Memo.pdf reproduces page one. answers.csv pairs every answer with its query. quality.csv and cities.csv detail the audit. economics.csv, by_city.csv, stores.csv and by_week.csv show the cost bridges.
- experiment.csv compares assigned users including non-buyers. The frequency estimate uses orders per assigned user. Conversion counts any night delivery. AOV uses total GMV divided by orders. User-level variation accounts for repeat purchases. Shared store spending makes allocated margin sensitive to how many orders each arm generates.
- app.py provides M5. Start at 29,343 night orders, select Hyderabad for 5,061, then SHYD00 for 1,260. Repeat is calculated within the selection. Week 1 starts 28 September. The experiment and forecast are overall analyses. Ask uses keyword rules, not an LLM. Named cities or day/night override those filters for supported comparisons. For rankings, set Store to All. Week and experiment group follow the sidebar. Evidence covers the full analysis. The scenario slider holds the unit contribution and store bill constant. It does not predict the results of a change in fees.
- extras.py builds the aggregate dashboard and forecast. Four one-step backtests give limited evidence for longer horizons. Forecast scenarios are planning assumptions.
- verify.py cross-checks all 12 answers using the original CSVs. test_app.py checks eight dashboard states and a chat response. Run both with assertions enabled.

## AI judgment and review

AI assisted with data profiling, code, analysis, tests, charts and report writing. An initial assumption that every customer ID matched the customer table failed for 917 raw rows. The check was tightened to verify these were QA records before excluding tests. A second implementation kept the last order copy, used integer paise, and mapped city labels directly. Its Q2 check failed until it trimmed whitespace in Bengaluru and Hyderabad. It then agreed with all 12 answers. These are automated cross-checks, with no independent human sign-off implied.

For review, trace one UTC order near midnight, recalculate 896 × ₹2,300 and compare the resulting bill with economics.csv. Check that experiment denominators sum to 42,000. Only the waiver was randomised. The data cannot establish what would happen if a store closed.

An early version of Ask sorted cities by contribution even for order-volume questions. The revised tests check the requested metric, including Bengaluru's 10,070 night orders. Unknown phrasings may still need a simpler question. The numerical tables and SQL are the source of record.

## Try the analysis

1. Start with Night, all cities and all weeks. Set volume change to zero. The result agrees with the reported loss. Increase it to 50% and explain which assumptions would need to hold.
2. In Ask, try “Compare day vs night AOV in Mumbai” or “Which city has the fewest orders?”
3. In Evidence, open Q6 to see how fixed cost enters once. Open Q12 to see how the left join retains non-buyers.
4. In Fee experiment, compare the first and last weeks. A short-lived increase in frequency cannot establish a lasting habit.
