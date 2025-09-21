# sciclassify/classification.py

from typing import List, Dict
from transformers import pipeline
from datasets import Dataset

def get_zero_shot_classifier(model_name: str = "facebook/bart-large-mnli", use_gpu=True):
    device = 0 if use_gpu else -1
    return pipeline("zero-shot-classification", model=model_name, device=device)

def classify_papers(
    papers: List[Dict],
    labels: List[str],
    threshold: float = 0.6,
    model_name: str = "facebook/bart-large-mnli",
    multi_label: bool = True,
    use_gpu: bool = True
) -> List[Dict]:
    """
    Classify papers using HuggingFace zero-shot pipeline (GPU-optimized).
    """

    classifier = get_zero_shot_classifier(model_name, use_gpu)

    # Build list of classification inputs
    classified = []
    for paper in papers:
        text = f"{paper.get('title', '')}. {paper.get('abstract', '')} {paper.get('keywords', '')}".strip()
        if not text:
            continue

        try:
            result = classifier(text[:4000], candidate_labels=labels, multi_label=multi_label)
            paper["classification"] = result
            classified.append(paper)
        except Exception as e:
            print(f"[ERROR] Failed to classify {paper.get('file', '[unknown]')}: {e}")

    return classified

def filter_by_label(papers: List[Dict], label: str, threshold: float = 0.6) -> List[Dict]:
    """
    Return only papers where the given label's score exceeds threshold.
    """
    filtered = []
    for paper in papers:
        classification = paper.get("classification")
        if classification:
            for l, s in zip(classification["labels"], classification["scores"]):
                if l.lower() == label.lower() and s >= threshold:
                    filtered.append({**paper, "score": s})
                    break
    return filtered