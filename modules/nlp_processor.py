"""Text preprocessing helpers built with NLTK."""

import re

import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

FALLBACK_STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "that",
    "the",
    "to",
    "with",
}


def download_nltk_resources():
    """Download required NLTK resources if they are not available locally."""
    resources = {
        "tokenizers/punkt": "punkt",
        "corpora/stopwords": "stopwords",
    }

    for resource_path, resource_name in resources.items():
        try:
            nltk.data.find(resource_path)
        except LookupError:
            try:
                nltk.download(resource_name, quiet=True)
            except Exception:
                # The app can still continue with simple fallbacks if download fails.
                pass


def to_lowercase(text):
    """Convert text to lowercase for easier matching."""
    return text.lower()


def tokenize_text(text):
    """Split text into tokens using NLTK, with a regex fallback if needed."""
    try:
        return word_tokenize(text)
    except LookupError:
        return re.findall(r"[a-zA-Z0-9+#.]+", text)


def remove_stopwords(tokens):
    """Remove common stopwords from a token list."""
    try:
        stop_words = set(stopwords.words("english"))
    except LookupError:
        stop_words = FALLBACK_STOPWORDS

    return [
        token
        for token in tokens
        if re.fullmatch(r"[a-z0-9+#.]+", token) and token not in stop_words
    ]


def preprocess_text(text):
    """Lowercase, tokenize, and remove stopwords from resume text."""
    download_nltk_resources()

    lowered_text = to_lowercase(text)
    cleaned_text = re.sub(r"[^a-z0-9+#.\s]", " ", lowered_text)
    tokens = tokenize_text(cleaned_text)
    filtered_tokens = remove_stopwords(tokens)

    return {
        "tokens": filtered_tokens,
        "cleaned_text": " ".join(filtered_tokens),
    }
