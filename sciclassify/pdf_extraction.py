# sciclassify/pdf_extraction.py

import os
import json
import re
import pdfplumber
import ollama
from glob import glob

# Force Ollama to use GPU (if available)
os.environ["OLLAMA_BACKEND"] = "cuda"


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract text from the first page of a PDF.
    """
    try:
        with pdfplumber.open(pdf_path) as pdf:
            if len(pdf.pages) == 0:
                return ""
            return pdf.pages[0].extract_text() or ""
    except Exception as e:
        print(f"[ERROR] Failed to extract text from {pdf_path}: {e}")
        return ""


def build_prompt(text: str) -> str:
    """
    Build a prompt for Ollama's LLM to extract title and authors.
    """
    return f"""You are a helpful assistant. From the scientific text below, extract:

- Title
- Authors

Respond ONLY with a valid JSON object in this format:
{{
  "title": "Example Title",
  "authors": ["Author One", "Author Two"]
}}

Scientific text:
{text}
"""


def run_local_llm_ollama(prompt: str) -> dict:
    """
    Call Ollama locally (Mistral model) to extract metadata.
    Includes JSON parsing + regex fallback.
    """
    try:
        response = ollama.chat(model="mistral", messages=[
            {"role": "user", "content": prompt}
        ])
        content = response["message"]["content"]

        try:
            return json.loads(content)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", content, re.DOTALL)
            if match:
                try:
                    return json.loads(match.group(0))
                except Exception:
                    return {}
            return {}
    except Exception as e:
        print(f"[ERROR] Ollama chat failed: {e}")
        return {}


def extract_metadata_from_pdf(pdf_path: str) -> dict:
    """
    High-level function: extract text, run LLM, return structured metadata.
    """
    text = extract_text_from_pdf(pdf_path)
    if not text or len(text.strip()) < 50:
        print(f"[WARN] Very short or no text found in {pdf_path}")
        return {"file": os.path.basename(pdf_path), "title": "", "authors": []}

    prompt = build_prompt(text)
    extracted_data = run_local_llm_ollama(prompt)

    return {
        "file": os.path.basename(pdf_path),
        "title": extracted_data.get("title", ""),
        "authors": extracted_data.get("authors", []),
    }
def process_pdf_folder(folder_path: str, output_path: str = "../results/extracted_title_author.json") -> list:
    """
    Processes all PDF files in a folder and saves extracted title + authors to a JSON.
    """
    pdf_files = glob(os.path.join(folder_path, "*.pdf"))
    results = []

    for pdf_file in pdf_files:
        print(f"[INFO] Processing {pdf_file}")
        result = extract_metadata_from_pdf(pdf_file)
        results.append(result)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"[DONE] Saved {len(results)} entries to {output_path}")
    return results