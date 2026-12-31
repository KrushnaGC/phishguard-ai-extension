"""URL feature extraction. Used by both training and the API,
so the model always sees features computed the same way."""
import re
from urllib.parse import urlparse

SUSPICIOUS_WORDS = [
    "login", "signin", "secure", "verify", "update", "account", "bank",
    "confirm", "password", "wallet", "bonus", "free", "support", "billing",
]
SHORTENERS = {"bit.ly", "tinyurl.com", "goo.gl", "t.co", "ow.ly", "is.gd", "buff.ly", "cutt.ly"}

FEATURE_NAMES = [
    "url_length", "host_length", "path_length", "query_length",
    "num_dots", "num_hyphens", "num_digits", "digit_ratio", "num_special_chars",
    "subdomain_count", "path_depth", "tld_length",
    "is_ip", "has_https", "has_at", "has_port", "has_punycode",
    "is_shortener", "suspicious_word_count",
]


def _normalise(url: str) -> str:
    url = url.strip()
    if "://" not in url:
        url = "http://" + url
    return url


def feature_dict(url: str) -> dict:
    """Returns {feature_name: value}. May raise ValueError on a malformed URL."""
    url = _normalise(url)
    p = urlparse(url)
    host = (p.hostname or "").lower()
    path, query = p.path or "", p.query or ""
    low = url.lower()

    is_ip = bool(re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host))
    labels = [x for x in host.split(".") if x]
    try:
        has_port = p.port is not None
    except ValueError:
        has_port = True

    digits = sum(c.isdigit() for c in url)
    return {
        "url_length": len(url),
        "host_length": len(host),
        "path_length": len(path),
        "query_length": len(query),
        "num_dots": url.count("."),
        "num_hyphens": url.count("-"),
        "num_digits": digits,
        "digit_ratio": digits / max(len(url), 1),
        "num_special_chars": sum(url.count(c) for c in "?=&%_~#!$*"),
        "subdomain_count": 0 if is_ip else max(len(labels) - 2, 0),
        "path_depth": path.count("/"),
        "tld_length": 0 if is_ip or len(labels) < 2 else len(labels[-1]),
        "is_ip": int(is_ip),
        "has_https": int(p.scheme == "https"),
        "has_at": int("@" in url),
        "has_port": int(has_port),
        "has_punycode": int("xn--" in host),
        "is_shortener": int(host in SHORTENERS),
        "suspicious_word_count": sum(w in low for w in SUSPICIOUS_WORDS),
    }


def extract_features(url: str) -> list:
    d = feature_dict(url)
    return [d[name] for name in FEATURE_NAMES]
