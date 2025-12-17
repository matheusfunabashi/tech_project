from typing import Dict

from models import get_kyc_status, set_kyc


def submit_kyc(address: str, face_image: str, document_image: str) -> Dict[str, str]:
    """
    Mock AI verification: if both images are non-empty, mark verified.
    """
    status = "in_review"
    if face_image and document_image:
        status = "verified"
    set_kyc(address, face_image or "", document_image or "", status)
    return {"status": status}


def fetch_status(address: str) -> Dict[str, str]:
    return {"status": get_kyc_status(address)}
from typing import Dict

from models import get_kyc_status, set_kyc


def submit_kyc(address: str, face_image: str, document_image: str) -> Dict[str, str]:
    """
    Mock AI verification: if both images are non-empty, mark verified.
    """
    status = "in_review"
    if face_image and document_image:
        status = "verified"
    set_kyc(address, face_image or "", document_image or "", status)
    return {"status": status}


def fetch_status(address: str) -> Dict[str, str]:
    return {"status": get_kyc_status(address)}

