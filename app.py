# app.py

import streamlit as st
import pandas as pd
from sciclassify.classification import classify_papers
from sciclassify.storage import (
    load_json,
    search_by_text,
    export_to_json
)
from sciclassify.arxiv_fetcher import search_arxiv

# Constants
DB_PATH = "results/papers.db"
MERGED_JSON_PATH = "results/merged_final_data.json"

# App config
st.set_page_config(page_title="SciClassify", layout="wide")
st.title("📚 SciClassify — Explore & Classify Scientific Papers")

# Store session state
if "fetched_papers" not in st.session_state:
    st.session_state["fetched_papers"] = []
if "local_papers" not in st.session_state:
    st.session_state["local_papers"] = load_json(MERGED_JSON_PATH)

# === Tabs ===
tab1, tab2, tab3 = st.tabs([
    "🔎 Search arXiv",
    "🧠 Classify Papers",
    "🔍 Search in Local DB"
])

# === Tab 1: Search arXiv ===
with tab1:
    st.subheader("🔎 Search Scientific Papers from arXiv")
    query = st.text_input("Enter search term (e.g. 'graph neural networks')", value="graph neural networks")
    num_results = st.slider("Number of results", 1, 25, 10)

    if st.button("Search arXiv"):
        with st.spinner("Fetching papers from arXiv..."):
            results = search_arxiv(query, max_results=num_results)
            st.session_state["fetched_papers"] = results

        if results:
            st.success(f"✅ Found {len(results)} papers from arXiv.")
            export_to_json(results, filename=f"arxiv_{query.replace(' ', '_')}")
            df = pd.DataFrame([{
                "Title": r["title"],
                "Authors": ", ".join(r["authors"]),
                "Abstract": r["abstract"][:300] + "..."
            } for r in results])
            st.dataframe(df)
        else:
            st.warning("⚠️ No results returned from arXiv.")

# === Tab 2: Classify ===
with tab2:
    st.subheader("🧠 Zero-Shot Classification")

    source = st.radio("Choose papers to classify:", ["Fetched from arXiv", "Static (local file)"])
    labels_input = st.text_input("Enter category/label(s), comma-separated:", value="Graph Neural Networks, Medical Imaging")
    threshold = st.slider("Minimum confidence threshold", 0.0, 1.0, 0.6)

    if st.button("Run Classification"):
        labels = [l.strip() for l in labels_input.split(",") if l.strip()]

        if not labels:
            st.error("Please enter at least one label.")
        else:
            if source == "Fetched from arXiv":
                papers = st.session_state.get("fetched_papers", [])
                label_tag = "fetched"
            else:
                papers = st.session_state.get("local_papers", [])
                label_tag = "static"

            if not papers:
                st.warning(f"No papers available from source: {source}")
            else:
                with st.spinner(f"Classifying {len(papers)} papers..."):
                    classified = classify_papers(papers, labels, threshold=threshold)

                    # Collect matched papers
                    matches = []
                    for paper in classified:
                        match_labels = [
                            f"{l} ({s:.2f})"
                            for l, s in zip(paper["classification"]["labels"], paper["classification"]["scores"])
                            if s >= threshold
                        ]
                        if match_labels:
                            matches.append({
                                "File": paper.get("file", "arXiv"),
                                "Title": paper["title"],
                                "Matches": ", ".join(match_labels)
                            })

                    if matches:
                        export_to_json(classified, filename=f"classified_{label_tag}")
                        st.success(f"✅ {len(matches)} papers matched.")
                        st.dataframe(pd.DataFrame(matches))
                    else:
                        st.warning("⚠️ No matches found above the threshold.")

# === Tab 3: Search in Local DB ===
with tab3:
    st.subheader("🔍 Search in Local (SQLite) DB")

    query = st.text_input("Search term (e.g. 'transformer')")
    field = st.radio("Search in:", ["title", "keywords"])

    if st.button("Search DB"):
        if not query.strip():
            st.error("Enter a valid search term.")
        else:
            with st.spinner("Searching database..."):
                results = search_by_text(DB_PATH, query=query, field=field)
                if results:
                    export_to_json(results, filename=f"search_{field}_{query.replace(' ', '_')}")
                    st.success(f"✅ Found {len(results)} matching papers.")
                    df = pd.DataFrame([{
                        "File": r["file"],
                        "Title": r["title"],
                        "Keywords": r["keywords"]
                    } for r in results])
                    st.dataframe(df)
                else:
                    st.warning("⚠️ No results found.")
