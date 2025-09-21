# sciclassify/storage.py

import json
import sqlite3
import os
from typing import List, Dict, Optional
from datetime import datetime

def save_json(path: str, data: List[Dict]):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_json(path: str) -> List[Dict]:
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_to_sqlite(db_path: str, papers: List[Dict]):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS papers (
            file TEXT PRIMARY KEY,
            title TEXT,
            authors TEXT,
            abstract TEXT,
            keywords TEXT,
            summary TEXT,
            classification TEXT
        )
    ''')

    for p in papers:
        c.execute('''
            INSERT OR REPLACE INTO papers VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            p.get('file'),
            p.get('title'),
            ', '.join(p.get('authors') or []),
            p.get('abstract'),
            p.get('keywords'),
            p.get('summary', ""),  # optional
            json.dumps(p.get('classification', {}))
        ))

    conn.commit()
    conn.close()
    print(f"[INFO] Saved {len(papers)} papers to {db_path}")

def query_by_label(db_path: str, label: str, min_score: float = 0.6) -> List[Dict]:
    """
    Returns papers where classification[label] >= min_score.
    Assumes 'classification' is stored as JSON string.
    """
    conn = sqlite3.connect(db_path)
    c = conn.cursor()

    results = []
    for row in c.execute('SELECT * FROM papers'):
        file, title, authors, abstract, keywords, summary, classification = row
        try:
            class_data = json.loads(classification or "{}")
            if class_data and "labels" in class_data:
                for lbl, score in zip(class_data["labels"], class_data["scores"]):
                    if lbl.lower() == label.lower() and score >= min_score:
                        results.append({
                            "file": file,
                            "title": title,
                            "authors": authors,
                            "abstract": abstract,
                            "keywords": keywords,
                            "classification": class_data
                        })
                        break
        except json.JSONDecodeError:
            continue

    conn.close()
    return results

def search_by_text(db_path: str, query: str, field: str = "title") -> List[Dict]:
    """
    Search papers by text match in 'title' or 'keywords'.
    """
    if field not in {"title", "keywords"}:
        raise ValueError("Search field must be 'title' or 'keywords'")

    conn = sqlite3.connect(db_path)
    c = conn.cursor()

    like_query = f"%{query.lower()}%"
    results = []

    for row in c.execute(f"SELECT * FROM papers WHERE LOWER({field}) LIKE ?", (like_query,)):
        file, title, authors, abstract, keywords, summary, classification = row
        results.append({
            "file": file,
            "title": title,
            "authors": authors,
            "abstract": abstract,
            "keywords": keywords,
            "summary": summary,
            "classification": json.loads(classification or "{}")
        })

    conn.close()
    return results

def export_to_json(
    papers: List[Dict],
    filename: str,
    debug_dir: str = None
):
    """
    Export papers to a JSON file inside debug/ folder.
    Automatically adds timestamp to filename.
    """
    if debug_dir is None:
        # This will place debug folder in the project root no matter where script runs from
        root_dir = os.path.dirname(os.path.abspath(__file__))  # points to sciclassify/
        debug_dir = os.path.join(root_dir, "..", "debug")

    os.makedirs(debug_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(debug_dir, f"{filename}_{timestamp}.json")

    with open(path, "w", encoding="utf-8") as f:
        json.dump(papers, f, indent=2, ensure_ascii=False)

    print(f"[DEBUG] Exported {len(papers)} items to {path}")