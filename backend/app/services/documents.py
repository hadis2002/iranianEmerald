"""Check actual file formats off the event loop, and retain immutable evidence."""
import hashlib
from io import BytesIO
from pathlib import Path

from PIL import Image
from pypdf import PdfReader
from sqlalchemy import func, select

from app.config import settings
from app.exceptions import BadRequestError, ConflictError
from app.models import OrderDocument

CERTIFICATES = ("origin", "health", "analysis", "transport", "insurance", "customs", "supporting")
FORMATS = {".png": "PNG", ".jpeg": "JPEG", ".jpg": "JPEG", ".webp": "WEBP"}


def validate_file(name: str, data: bytes, *, pdf_only=False) -> str:
    suffix = Path(name).suffix.lower()
    if not data or len(data) > settings.max_upload_mb * 1024 * 1024:
        raise BadRequestError("Invalid file size")
    try:
        if suffix == ".pdf" and data.startswith(b"%PDF-") and data.rstrip().endswith(b"%%EOF"):
            reader = PdfReader(BytesIO(data), strict=True)
            if reader.is_encrypted or not 1 <= len(reader.pages) <= 150:
                raise ValueError()
            root = reader.root_object
            if (any(k in root for k in ("/OpenAction", "/AA", "/Collection"))
                    or any(k in root.get("/Names", {}) for k in ("/EmbeddedFiles", "/JavaScript"))
                    or any("/AA" in page for page in reader.pages)):
                raise ValueError()
            return "pdf"
        if not pdf_only and suffix in FORMATS:
            with Image.open(BytesIO(data), formats=[FORMATS[suffix]]) as image:
                if image.width * image.height > 16_000_000 or getattr(image, "n_frames", 1) != 1:
                    raise ValueError()
                image.verify()
            with Image.open(BytesIO(data), formats=[FORMATS[suffix]]) as image:
                image.load()
            return suffix[1:]
    except Exception as exc:
        raise BadRequestError("Invalid document") from exc
    raise BadRequestError("Unsupported document")


async def store_document(db, order, author, kind, media, content):
    # The caller locks the parent order before assigning a revision.
    digest = hashlib.sha256(content).hexdigest()
    version = await db.scalar(select(func.max(OrderDocument.version)).where(
        OrderDocument.order_id == order.id, OrderDocument.kind == kind))
    if (version or 0) >= 50:
        raise ConflictError("Maximum document revisions reached")
    row = OrderDocument(order_id=order.id, author_id=author.id, kind=kind,
                        version=(version or 0) + 1, media=media, digest=digest, content=content)
    db.add(row)
    await db.flush()
    return {"id": row.id, "version": row.version, "kind": kind, "sha256": digest,
            "at": row.created_at.isoformat(), "media": media}
