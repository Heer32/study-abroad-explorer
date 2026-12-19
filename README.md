# Study Abroad Explorer

A small web app that compares **Germany, Canada, the USA and Spain** for a master's degree, based on your yearly budget and what matters to you (low cost vs. time to work after studying).

**Live app:** [https://heer-study-abroad-explorer.streamlit.app/]

## What it does
- Shows yearly cost (tuition + living) for each country
- Shows how long you can stay and work after your degree, and the path to permanent residence
- Ranks the countries using two sliders for your priorities and one for your budget
- Every row has a source link and the date it was last checked

## How the data was made
`country_facts.csv` is my own research from official or university sources (e.g. Make it in Germany, EduCanada, university international offices). Money values are rounded estimates converted to USD, so they are good for comparing countries, not for exact budgeting. Rules change often: check the source link before relying on any row.

## Run it yourself
```
pip install -r requirements.txt
streamlit run app.py
```

## Files
- `app.py`: the Streamlit app
- `explore.ipynb`: the analysis notebook (cleaning checks, charts, scoring)
- `country_facts.csv`: the data
- `requirements.txt`: Python packages

## What I'd add next
- A university rankings dataset (e.g. from Kaggle) to show top universities per country
- More countries
