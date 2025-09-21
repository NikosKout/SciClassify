# sciclassify/text_cleaning.py

import re
from typing import List

def basic_clean(text: str) -> str:
    if not text:
        return ""
    text = text.replace('\n', ' ')
    text = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def clean_keywords(text: str) -> str:
    if not text:
        return ""

    # Remove common bullet characters
    text = text.replace('\n', ' ')
    text = text.replace('•', ',')
    text = text.replace('–', ',')
    text = text.replace(';', ',')
    text = re.sub(r'\s+', ' ', text)

    # Remove common heading intrusions
    stopwords = [
        'introduction', 'abstract', 'background', 'methods',
        'results', 'conclusion', 'references', 'related work'
    ]
    for word in stopwords:
        pattern = rf'\b{word}\b.*'
        text = re.sub(pattern, '', text, flags=re.IGNORECASE)

    # Only keep first 1–2 lines worth of text (prevent overflow)
    keywords = text.strip().split(',')
    keywords = [kw.strip(" .-") for kw in keywords if kw.strip()]

    # Keep max 10 keywords to be safe
    return ', '.join(keywords[:10])

def clean_author_name(name: str) -> str:
    name = re.sub(r'\{[^}]+\}@[\w\.-]+', '', name)
    name = re.sub(r'\b[\w\.-]+@[\w\.-]+\.\w+\b', '', name)
    name = re.sub(r'\([^)]*\)', '', name)
    name = re.sub(r'\[[^\]]*\]', '', name)
    name = re.sub(r'[\*\d\'\"]+', '', name)
    name = re.sub(r'\b[A-Za-z0-9.-]+\.edu\.?[a-z]*\b', '', name)
    name = re.sub(r'\b[A-Za-z0-9.-]+\.com\b', '', name)
    name = re.split(r'\b(University|Institute|College|School|China|USA|UK|France|Germany|Japan)\b', name)[0]
    return name.strip(" ,\n\t")

def clean_authors_field(authors: List[str]) -> List[str]:
    joined = ', '.join(authors)
    joined = re.split(r'@', joined)[0]
    raw_names = re.split(r',|\band\b|&|;', joined)

    cleaned = []
    for name in raw_names:
        cleaned_name = clean_author_name(name)
        if cleaned_name and cleaned_name not in cleaned:
            cleaned.append(cleaned_name)

    return cleaned

def clean_abstract(text: str) -> str:
    if not text:
        return ""
    text = text.replace('\n', ' ')
    text = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', text)  # split camelCase if any
    text = re.sub(r'\s+', ' ', text)
    return text.strip()
