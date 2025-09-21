#  SciClassify — Scientific Paper Classifier using LLMs

SciClassify is a modular, NLP-based pipeline that allows users to:
-  Search for scientific papers via the [arXiv API](https://arxiv.org/help/api/index)
-  Perform **zero-shot classification** using LLMs (e.g., BART, RoBERTa)
-  Search local papers by title/keywords
-  Store and query results using SQLite
-  Explore everything via a clean **Streamlit interface**

---

##  Features

-  **PDF metadata extraction** (title, abstract, keywords, authors)
-  **Streamlit UI** for classification & search
-  **arXiv API integration** — fetch live papers on any topic
-  **Zero-shot classification** with custom user-defined categories
-  **SQLite backend** for fast local queries
-  **Debug JSON exports** for logging/testing
-  Modular codebase, ready for FastAPI or CLI expansion

---

##  Tech Stack

-  Python 3.10+
-  HuggingFace Transformers
-  Streamlit
-  SQLite
-  pdfplumber
-  arXiv API

---

## Run the App

> First, clone the repo and install dependencies.

```bash
git clone https://github.com/NikosKout/SciClassify.git
cd sciclassify
python -m venv venv
source venv/bin/activate    # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
```

##  Run the Streamlit UI:

```bash
streamlit run app.py
```

## Project Structure

```bash
sciclassify/
├── __init__.py
├── api.py               # (optional FastAPI backend)
├── arxiv_fetcher.py     # live paper search from arXiv
├── abstract_extraction.py
├── classification.py
├── merging.py
├── pdf_extraction.py
├── storage.py           # JSON, SQLite, export
├── text_cleaning.py
├── utils.py             # (optional: helper functions)

data/                    # Static PDFs (for benchmarking)
results/                 # Merged JSONs, SQLite DB
debug/                   # Exported logs from UI
app.py                   # Streamlit interface
requirements.txt
README.md

---

##  Author

>  Built by [Nikos Kout](https://github.com/NikosKout)  
>  [GitHub](https://github.com/NikosKout)

