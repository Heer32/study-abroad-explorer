import pandas as pd
import streamlit as st

st.set_page_config(page_title="Study Abroad Explorer", page_icon="🌍", layout="wide")


@st.cache_data
def load_data(path="country_facts.csv"):
    df = pd.read_csv(path)
    df["total_cost_per_year_usd"] = df["tuition_per_year_usd"] + df["living_cost_per_year_usd"]
    return df


def score_countries(df, budget, w_cost, w_work):
    """Score each country from 0 to 100 using the user's budget and priorities."""
    out = df.copy()

    # Cost score: 100 if the yearly cost is half your budget or less,
    # 50 if it equals your budget, 0 if it is 50% over your budget.
    ratio = out["total_cost_per_year_usd"] / budget
    out["cost_score"] = (100 * (1.5 - ratio)).clip(lower=0, upper=100)

    # Work score: months of post-study work permit compared with the longest one.
    out["work_score"] = 100 * out["post_study_work_months"] / out["post_study_work_months"].max()

    # Does the country fit inside the budget at all?
    out["fits_budget"] = out["total_cost_per_year_usd"] <= budget

    total_weight = w_cost + w_work
    if total_weight == 0:
        out["final_score"] = 0.0
    else:
        out["final_score"] = (w_cost * out["cost_score"] + w_work * out["work_score"]) / total_weight

    # Countries that fit your budget always rank above those that do not.
    return out.sort_values(["fits_budget", "final_score"], ascending=[False, False]).reset_index(drop=True)


df = load_data()

st.title("🌍 Study Abroad Explorer")
st.caption(
    "Compare Germany, Canada, the USA and Spain for a master's degree. "
    "Facts come from official sources (links below); rules change, so always re-check before deciding."
)

with st.sidebar:
    st.header("Your priorities")
    budget = st.slider("Yearly budget in USD (tuition + living)", 5000, 60000, 25000, step=1000)
    w_cost = st.slider("How much does a low cost matter? (0-10)", 0, 10, 7)
    w_work = st.slider("How much does time to work after studying matter? (0-10)", 0, 10, 5)

ranked = score_countries(df, budget, w_cost, w_work)
best = ranked.iloc[0]

if w_cost + w_work == 0:
    st.info("Move at least one priority slider above 0 to get a ranking.")
elif best["fits_budget"]:
    st.success(f"Best match for you: **{best['country']}** (score {best['final_score']:.0f} out of 100)")
else:
    cheapest = ranked.loc[ranked["total_cost_per_year_usd"].idxmin()]
    st.warning(
        f"No country fits a budget of {budget:,} USD per year. "
        f"The closest option is **{cheapest['country']}** at about {cheapest['total_cost_per_year_usd']:,.0f} USD per year."
    )

left, right = st.columns(2)

with left:
    st.subheader("Ranking")
    table = ranked[["country", "final_score", "fits_budget", "total_cost_per_year_usd", "post_study_work_months"]].copy()
    table["fits_budget"] = table["fits_budget"].map({True: "Yes", False: "No"})
    table.columns = ["Country", "Score", "Fits budget?", "Cost per year (USD)", "Months to work after studying"]
    table["Score"] = table["Score"].round(0)
    st.dataframe(table, hide_index=True)

with right:
    st.subheader("Yearly cost (USD)")
    st.bar_chart(ranked.set_index("country")[["tuition_per_year_usd", "living_cost_per_year_usd"]])
    st.caption(f"Your budget: {budget:,} USD per year")

st.subheader("Details and sources")
for _, row in ranked.iterrows():
    with st.expander(row["country"]):
        st.write(f"**After studying:** {row['post_study_work']}")
        st.write(f"**Path to permanent residence:** {row['pr_pathway']}")
        st.write(f"**Notes:** {row['notes']}")
        st.write(f"**Source:** {row['source_link']}  \n**Last checked:** {row['last_checked']}")

with st.expander("How the score works"):
    st.write(
        "Cost score: 100 if a country costs half your budget or less, 50 if it equals your budget, "
        "0 if it is 50% over. Work score: months of post-study work permit compared with the longest. "
        "The final score is a weighted average using your two priority sliders. "
        "Countries that fit inside your budget always rank above those that do not."
    )

st.caption(
    "This is a student project for comparing options, not legal or financial advice. "
    "Money values are rounded estimates in USD."
)
