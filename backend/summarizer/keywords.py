import re


def extract_keywords(text: str, limit: int = 12) -> list[str]:
    if not text.strip():
        return []

    words = re.findall(r"\b[a-zA-Z][a-zA-Z0-9-]{3,}\b", text.lower())
    scores: dict[str, int] = {}
    for index, word in enumerate(words):
        scores[word] = scores.get(word, 0) + 1
        if index < 200:
            scores[word] += 1

    ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
    return [word for word, _score in ranked[:limit]]
