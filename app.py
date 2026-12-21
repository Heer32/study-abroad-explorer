import pandas as pd
import streamlit as st

st.set_page_config(page_title="Study Abroad Explorer", page_icon="🌍", layout="wide")


@st.cache_data
def load_data(path="country_facts.csv"):
    df = pd.read_csv(path)
    df["total_cost_per_year_usd"] = df["tuition_per_year_usd"] + df["living_cost_per_year_usd"]
    return df


def score_countries(df, budget, w_cost, w_work, w_search, w_unis):
    """Score each country from 0 to 100 using the user's budget and four priorities."""
    out = df.copy()

    # 1. Cost score: 100 if the yearly cost is half your budget or less,
    #    50 if it equals your budget, 0 if it is 50% over your budget.
    ratio = out["total_cost_per_year_usd"] / budget
    out["cost_score"] = (100 * (1.5 - ratio)).clip(lower=0, upper=100)

    # 2. Work score: months of post-study work permit compared with the longest one.
    out["work_score"] = 100 * out["post_study_work_months"] / out["post_study_work_months"].max()

    # 3. Search score: 100 if you may work while you search for a job, otherwise 0.
    out["search_score"] = (out["can_work_while_searching"] == "Yes") * 100.0

    # 4. University score: top-200 universities compared with the country that has the most.
    out["uni_score"] = 100 * out["top200_universities"] / out["top200_universities"].max()

    # Does the country fit inside the budget at all?
    out["fits_budget"] = out["total_cost_per_year_usd"] <= budget

    total_weight = w_cost + w_work + w_search + w_unis
    if total_weight == 0:
        out["final_score"] = 0.0
    else:
        out["final_score"] = (
            w_cost * out["cost_score"]
            + w_work * out["work_score"]
            + w_search * out["search_score"]
            + w_unis * out["uni_score"]
        ) / total_weight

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
    w_work = st.slider("How much does a long post-study work period matter? (0-10)", 0, 10, 5)
    w_search = st.slider("How much does being allowed to work during your job search matter? (0-10)", 0, 10, 3)
    w_unis = st.slider("How much do top-ranked universities matter? (0-10)", 0, 10, 5)

ranked = score_countries(df, budget, w_cost, w_work, w_search, w_unis)
best = ranked.iloc[0]

if w_cost + w_work + w_search + w_unis == 0:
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
    table = ranked[["country", "final_score", "fits_budget", "total_cost_per_year_usd",
                    "post_study_work_months", "can_work_while_searching", "top200_universities"]].copy()
    table["fits_budget"] = table["fits_budget"].map({True: "Yes", False: "No"})
    table.columns = ["Country", "Score", "Fits budget?", "Cost per year (USD)",
                     "Months to work after studying", "Work while searching?", "Top-200 universities"]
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
        "Each country gets four scores from 0 to 100. Cost: 100 if it costs half your budget or less, "
        "50 if it equals your budget, 0 if it is 50% over. Work period: months of post-study work permit "
        "compared with the longest. Work while searching: 100 if you may work during your job search, "
        "otherwise 0. Universities: number of top-200 universities (Times Higher Education World University "
        "Rankings 2027) compared with the country that has the most. The final score is an average weighted by "
        "your four priority sliders, and countries that fit your budget always rank above those that do not."
    )

st.caption(
    "This is a student project for comparing options, not legal or financial advice. "
    "Money values are rounded estimates in USD."
)
