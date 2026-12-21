"""Transport compatibility; not a substitute for the parties' reviewed contract."""
from app.exceptions import BadRequestError

INCOTERMS = ("EXW", "FCA", "CPT", "CIP", "DAP", "DPU", "DDP", "FAS", "FOB", "CFR", "CIF")
WATER_ONLY = frozenset(("FAS", "FOB", "CFR", "CIF"))
MODES = ("road", "air", "rail", "sea", "inland_waterway", "multimodal")


def validate_transport(rule, mode):
    if rule not in INCOTERMS or (mode is not None and mode not in MODES):
        raise BadRequestError("Invalid delivery rule or transport mode")
    if rule in WATER_ONLY and mode not in {"sea", "inland_waterway"}:
        raise BadRequestError("This rule requires sea or inland waterway transport")

