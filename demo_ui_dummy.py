import streamlit as st
import pandas as pd

st.set_page_config(page_title="EQR Demo Grid View", layout="wide")

st.title("🔍 EQR: Explainable Query Recommendation (Demo Grid UI)")

st.markdown("""
This mock UI recreates the six-step workflow used in the *Motivating Scenario* 
and *Demonstration Section*.  
""")

st.divider()

# ---------------------------------------------------------
# Example query
# ---------------------------------------------------------
example_query = """
SELECT a.Name, SUM(il.UnitPrice * il.Quantity) AS revenue
FROM InvoiceLine il
JOIN Track t ON il.TrackId = t.TrackId
JOIN Album al ON t.AlbumId = al.AlbumId
JOIN Artist a ON al.ArtistId = a.ArtistId
WHERE il.InvoiceDate >= '2010-01-01'
GROUP BY a.Name;
""".strip()

# ---------------------------------------------------------
# ROW 1: Panels 1, 2, 3
# ---------------------------------------------------------
col1, col2, col3 = st.columns(3)

# ① Enter SQL Query
with col1:
    st.subheader("① Enter SQL Query")
    st.text_area("SQL Query", example_query, height=280)
    st.button("Analyze Query", key="analyze_btn")

# ② Workload Insights — Plain Language
with col2:
    st.subheader("② Workload Insights")
    st.markdown("""
### Frequent Patterns Found in Past Queries  
- **Temporal filters** such as `il.InvoiceDate >= '2010-01-01'` appear frequently.  
- **Artist-level group-by** operations occur in many analytical workloads.  
- **Common join pattern:** Artist → Album → Track → InvoiceLine.  
- Analysts frequently explore **year-wise revenue breakdowns**.  

These patterns indicate that users regularly perform **artist comparisons** and 
**time-based trend analysis** in the system.
""")

# ③ LLM Interpretation — Plain Language
with col3:
    st.subheader("③ Semantic Interpretation")
    st.markdown("""
### Themes Identified  
- Revenue trend analysis over time.  
- Artist-level drill-down exploration.  

### Likely User Intent  
- Compare artist revenues across different years.  
- Investigate temporal performance patterns.  

### Narrative Summary  
Analysts in previous workloads frequently filtered by year and aggregated by artist 
to study revenue progression over time.  
Your current query fits naturally into this analytical pattern.
""")

st.divider()

# ---------------------------------------------------------
# ROW 2: Panels 4, 5, 6
# ---------------------------------------------------------
col4, col5, col6 = st.columns(3)

# ④ Scoring Preference
with col4:
    st.subheader("④ Scoring Preference")
    st.slider(
        "Balance: Workload Evidence ↔ Semantic Meaning",
        min_value=0.0,
        max_value=1.0,
        value=0.45,
        key="score_slider"
    )
    st.button("Generate Recommendations", key="generate_btn")

# ⑤ Ranked Recommendations
with col5:
    st.subheader("⑤ Ranked Recommendations")

    dummy_rec = pd.DataFrame([
        {
            "recommendation": (
                "SELECT a.Name, YEAR(il.InvoiceDate) AS year, "
                "SUM(il.UnitPrice * il.Quantity) AS revenue "
                "FROM InvoiceLine il "
                "JOIN Track t ON il.TrackId = t.TrackId "
                "JOIN Album al ON t.AlbumId = al.AlbumId "
                "JOIN Artist a ON al.ArtistId = a.ArtistId "
                "WHERE il.InvoiceDate >= '2010-01-01' "
                "GROUP BY a.Name, YEAR(il.InvoiceDate);"
            ),
            "score": 9.1,
            "evidence": "Year-wise grouping is a common workload pattern."
        }
    ])

    st.dataframe(dummy_rec, use_container_width=True, height=250)

# ⑥ Explanation Panel — Plain Language
with col6:
    st.subheader("⑥ Explanation Panel")

    st.markdown("### Recommended Query")
    st.code(dummy_rec["recommendation"][0], language="sql")

    st.markdown("### Why This Refinement?")
    st.markdown("""
**Structural Change:**  
- Adds `YEAR(il.InvoiceDate)` to enable temporal grouping of revenue.

**Workload Evidence:**  
- Past users frequently conducted year-wise trend analysis.  
- Artist-level revenue breakdown appears across many workload sessions.

**Semantic Justification:**  
- Matches user intent to explore artist performance over time.  
- Helps reveal seasonal or yearly variations in revenue.
""")
