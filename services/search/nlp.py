# nlp_utils.py

from database import get_process_catalog, get_tasks_by_process

try:
    import spacy
    _nlp = spacy.load("en_core_web_sm")
except Exception:
    _nlp = None

def answer_question(query):
    """
    A simple offline Q&A: tokenizes the query via spaCy (if available),
    then finds matching processes or tasks containing any lemma/keyword.
    """
    # Extract keywords
    if _nlp:
        doc = _nlp(query)
        keywords = [token.lemma_.lower() for token in doc
                    if token.pos_ in ("NOUN", "PROPN", "VERB", "ADJ")]
    else:
        keywords = query.lower().split()

    results = []

    # Search in process names and descriptions
    for proc in get_process_catalog():
        pid, name, desc = proc['id'], proc['name'], proc['description']
        status = proc.get('status') or 'Draft'
        version = proc.get('version') or 'v1.0'
        text = f"{name} {desc}".lower()
        if any(kw in text for kw in keywords):
            results.append(f"Process {pid}: {name} [{version}] ({status}) – {desc}")

    # Search in tasks
    for proc in get_process_catalog():
        pid = proc['id']
        status = proc.get('status') or 'Draft'
        version = proc.get('version') or 'v1.0'
        for t in get_tasks_by_process(pid):
            text = f"{t['actor']} {t['category']} {t['subtype']} {t['label']}".lower()
            if any(kw in text for kw in keywords):
                results.append(f"[Task] P{pid} [{version}] ({status}): {t['actor']} → {t['label']}")

    return "\n".join(results) if results else "No matches found."
