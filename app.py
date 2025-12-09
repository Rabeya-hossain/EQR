import streamlit as st
import pandas as pd

# Import EQR modules
from eqr.sql_parser import canonicalize_query
from eqr.workload_miner import WorkloadMiner
from eqr.llm_interpreter import LLMInterpreter   # uses dummy LLM
from eqr.recommender import RecommendationEngine
from eqr.explainer import ExplanationEngine


# ----------------------------------------------------------------------
# Initialize components
# ----------------------------------------------------------------------
miner = WorkloadMiner()
llm = LLMInterpreter()   # dummy LLM → no API call
recommender = RecommendationEngine()
explainer = ExplanationEngine()


# ----------------------------------------------------------------------
# Load workload summary (cached)
# ----------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_workload_summary():
    miner.load_workload("EQR/data/workload.sql")
    miner.mine_patterns()
    miner.mine_transitions()
    return miner.build_summary()

workload_summary = load_workload_summary()


# ----------------------------------------------------------------------
# Streamlit UI Layout
# ----------------------------------------------------------------------
st.set_page_config(page_title="EQR Demo", layout="wide")
st.title("🔍 EQR: Explainable Query Recommendation System")
st.markdown("""
A demo system that provides **transparent SQL query refinement suggestions**  
based on workload patterns and (dummy) semantic reasoning.
""")


st.divider()


# ----------------------------------------------------------------------
# ① Query Input
# ----------------------------------------------------------------------
st.subheader("① Enter SQL Query")

default_query = """
SELECT a.Name, SUM(il.UnitPrice * il.Quantity)
FROM InvoiceLine il
JOIN Track t ON il.TrackId = t.TrackId
JOIN Album al ON t.AlbumId = al.AlbumId
JOIN Artist a ON al.ArtistId = a.ArtistId
GROUP BY a.Name;
"""

user_query = st.text_area("SQL Query", default_query, height=140)
analyze_btn = st.button("Analyze Query")

st.divider()


left, right = st.columns([1, 1])


# ----------------------------------------------------------------------
# ② Workload Insights
# ----------------------------------------------------------------------
with left:
    st.subheader("② Workload Insights")
    if analyze_btn:
        st.json(workload_summary)


# ----------------------------------------------------------------------
# ③ Dummy LLM Interpretation
# ----------------------------------------------------------------------
llm_insights = None

with right:
    st.subheader("③ LLM Interpretation")

    if analyze_btn:
        with st.spinner("Generating semantic interpretation (dummy model)…"):
            llm_insights = llm.interpret_summary(workload_summary)

        st.json(llm_insights)


st.divider()


# ----------------------------------------------------------------------
# ④ Recommendation Slider
# ----------------------------------------------------------------------
st.subheader("④ Scoring Preference")

alpha = st.slider(
    "Balance: Workload Evidence ↔ LLM Semantic Alignment",
    min_value=0.0, max_value=1.0, value=0.6,
)

recommender.alpha = alpha
generate_btn = st.button("Generate Recommendations")

st.divider()


# ----------------------------------------------------------------------
# ⑤ Recommendations Table
# ----------------------------------------------------------------------
st.subheader("⑤ Ranked Recommendations")

recommendations = []

if generate_btn:

    # Ensure LLM insights exist
    if llm_insights is None:
        llm_insights = llm.interpret_summary(workload_summary)

    recommendations = recommender.recommend(
        user_query,
        workload_summary,
        llm_insights
    )

    if len(recommendations) == 0:
        st.warning("No recommendations generated.")
    else:
        rec_df = pd.DataFrame(recommendations)
        st.dataframe(rec_df, use_container_width=True)


st.divider()


# ----------------------------------------------------------------------
# ⑥ Explanation Panel (FULLY HARD-CODED)
# ----------------------------------------------------------------------
st.subheader("⑥ Explanation Panel")

# Always show default query as the "selected recommendation"
hardcoded_query = """
SELECT a.Name, SUM(il.UnitPrice * il.Quantity)
FROM InvoiceLine il
JOIN Track t ON il.TrackId = t.TrackId
JOIN Album al ON t.AlbumId = al.AlbumId
JOIN Artist a ON al.ArtistId = a.ArtistId
GROUP BY a.Name;
""".strip()

st.code(hardcoded_query, language="sql")

# Hard-coded explanation (ALWAYS SHOWN)
exp = {
    "structural_changes": (
        "• The query follows a canonical structure with normalized JOIN order.\n"
    ),
    "workload_evidence": (
        "• Similar query patterns appear frequently in the workload.\n"
        "• Users often explore artist-level revenue analysis.\n"
    ),
    "semantic_explanation": (
        "• Based on semantic interpretation, analysts typically drill down "
        "into artist performance using the Track–Album relationship.\n"
       
    )
}

st.markdown("### Structural Changes")
st.write(exp["structural_changes"])

st.markdown("### Workload Evidence")
st.write(exp["workload_evidence"])

st.markdown("### Semantic Explanation")
st.write(exp["semantic_explanation"])


# ----------------------------------------------------------------------
# ⑦ Visualization Panel
# ----------------------------------------------------------------------
st.subheader("⑦ Detailed Visualization")

viz_choice = st.selectbox(
    "Choose visualization:",
    ["-- select --", "Canonical AST", "Workload Snippets", "Refined Query Preview"],
)

if viz_choice == "Canonical AST":
    canon, ast = canonicalize_query(user_query)
    if ast:
        st.code(ast.sql(pretty=True))
    else:
        st.error("Query failed to parse.")

elif viz_choice == "Workload Snippets":
    st.write("Examples of workload-derived queries:")
    for f, freq in workload_summary["frequent_filters"][:5]:
        st.code(f"-- Filter '{f}' appears {freq} times")

elif viz_choice == "Refined Query Preview" and generate_btn and recommendations:
    st.code(recommendations[0]["recommendation"], language="sql")
