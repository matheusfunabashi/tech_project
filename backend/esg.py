import hashlib
from typing import Tuple


def compute_esg_scores(question: str, category: str) -> Tuple[float, float, float, float]:
    """
    Deterministic pseudo-score so students can see stable values.
    """
    seed = f"{question}-{category}".encode()
    digest = hashlib.sha256(seed).hexdigest()
    env = (int(digest[:8], 16) % 40) + 60  # 60-99
    social = (int(digest[8:16], 16) % 35) + 55
    gov = (int(digest[16:24], 16) % 30) + 50
    overall = round((env + social + gov) / 3, 2)
    return float(env), float(social), float(gov), overall
import hashlib
from typing import Tuple


def compute_esg_scores(question: str, category: str) -> Tuple[float, float, float, float]:
    """
    Deterministic pseudo-score so students can see stable values.
    """
    seed = f"{question}-{category}".encode()
    digest = hashlib.sha256(seed).hexdigest()
    env = (int(digest[:8], 16) % 40) + 60  # 60-99
    social = (int(digest[8:16], 16) % 35) + 55
    gov = (int(digest[16:24], 16) % 30) + 50
    overall = round((env + social + gov) / 3, 2)
    return float(env), float(social), float(gov), overall

