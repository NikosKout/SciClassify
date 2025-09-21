# sciclassify/abstract_extraction.py

import os
import pdfplumber
import re
from typing import Dict


def extract_text_from_first_pages(path: str, num_pages: int = 1) -> str:
    text = ""
    try:
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages[:min(num_pages, len(pdf.pages))]:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

        # Fix hyphenated line breaks: "recogni-\n    tion" → "recognition"
        text = re.sub(r'(\w+)-\s*\n\s*(\w+)', r'\1\2', text)

        # Remove leftover line breaks
        text = re.sub(r'\n+', ' ', text)

        return text

    except Exception as e:
        print(f"⚠️ Failed to extract text from {path}: {e}")
        return ""


def extract_abstract_and_keywords(text: str) -> Dict[str, str]:
    abstract = ""
    keywords = ""

    abstract_match = re.search(
        r'Abstract\.?\s+(.*?)(?=\b(?:Keywords|Index Terms|1\s+Introduction|I\.\s+Introduction))',
        text,
        re.DOTALL | re.IGNORECASE,
    )
    if abstract_match:
        abstract = abstract_match.group(1).strip()

    keyword_match = re.search(
        r'\b(?:Keywords|Index Terms)\b\s*[:\.]?\s*(.+?)(?=(?:\n|[A-Z][a-z]+:|[1I][\.\s]+|Introduction|Abstract|Background|Methods|Results|Conclusion))',
        text,
        re.IGNORECASE | re.DOTALL,
    )
    if keyword_match:
        keywords = keyword_match.group(1).strip()
    else:
        # Fallback: just grab the line after "Keywords:"
        keyword_match2 = re.search(r'\b(?:Keywords|Index Terms)\b[:\.]?\s*(.*)', text, re.IGNORECASE)
        if keyword_match2:
            keywords = keyword_match2.group(1).strip().split('\n')[0]

    return {
        "abstract": abstract,
        "keywords": keywords
    }



def process_abstracts_folder(folder_path: str, output_path: str = "../results/extracted_abstr_kwrds.json") -> list:
    """
    Processes all PDFs in the folder and extracts abstract + keywords.
    """
    results = []
    pdf_files = [f for f in os.listdir(folder_path) if f.lower().endswith(".pdf")]

    print(f"[INFO] Found {len(pdf_files)} PDF(s) in {folder_path}")
    
    for filename in pdf_files:
        full_path = os.path.join(folder_path, filename)
        print(f"→ Processing {filename}")

        try:
            text = extract_text_from_first_pages(full_path, num_pages=2)
            meta = extract_abstract_and_keywords(text)

            results.append({
                "file": filename,
                "abstract": meta['abstract'],
                "keywords": meta['keywords']
            })

        except Exception as e:
            print(f"⚠️ Error processing {filename}: {e}")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        import json
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"[DONE] Saved {len(results)} entries to {output_path}")
    return results