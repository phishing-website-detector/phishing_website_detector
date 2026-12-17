import re
from urllib.parse import urlparse
import tldextract

SUSPICIOUS_WORDS = ["login", "verify", "update", "secure", "account",
                    "bank", "paypal", "signin", "confirm", "password"]

def extract_features(url: str) -> dict:
    url = str(url).strip()
    parsed = urlparse(url if "://" in url else "http://" + url)
    host = parsed.netloc
    ext = tldextract.extract(url)
    return {
        "url_length": len(url),
        "host_length": len(host),
        "path_length": len(parsed.path),
        "num_dots": url.count("."),
        "num_hyphens": url.count("-"),
        "num_at": url.count("@"),
        "num_question": url.count("?"),
        "num_equal": url.count("="),
        "num_slash": url.count("/"),
        "num_digits": sum(c.isdigit() for c in url),
        "num_subdomains": len(ext.subdomain.split(".")) if ext.subdomain else 0,
        "has_ip": 1 if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host.split(":")[0]) else 0,
        "is_https": 1 if parsed.scheme == "https" else 0,
        "has_suspicious_word": 1 if any(w in url.lower() for w in SUSPICIOUS_WORDS) else 0,
        "double_slash_in_path": 1 if "//" in parsed.path else 0,
        "tld_length": len(ext.suffix),
    }
    