# Study Abroad Explorer

A small web app that compares **Germany, Canada, the USA and Spain** for a master's degree, based on your yearly budget and what matters to you.

**Live app:** https://heer-study-abroad-explorer.streamlit.app/

## What it does
- Shows yearly cost (tuition + living) for each country
- Shows how long you can stay and work after your degree, whether you can work during your job search, and the path to permanent residence
- Shows how many universities each country has in the top 200 (Times Higher Education World University Rankings 2027)
- Ranks the countries using one slider for your budget and four sliders for your priorities
- Every row has a source link and the date it was last checked

## How the data was made
`country_facts.csv` is my own research from official or university sources (e.g. Make it in Germany, IRCC and EduCanada, Spanish consulate pages, university international offices). Money values are rounded estimates converted to USD, so they are good for comparing countries, not for exact budgeting. Rules change often: check the source link before relying on any row.

## A bug I found and fixed
My first scoring used only cost and post-study work months. Only Spain or Canada could ever win, because Spain beat Germany on both measures and Canada beat the USA on both. Adding two more criteria (working while you search, and university strength) means every country can now come first, depending on your priorities.

## Run it yourself
```
pip install -r requirements.txt
streamlit run app.py
```

## Files
- `app.py`: the Streamlit app
- `explore.ipynb`: the analysis notebook (checks, charts, scoring)
- `country_facts.csv`: the data
- `requirements.txt`: Python packages

## What I'd add next
- More countries
- Program-level tuition for specific master's degrees
