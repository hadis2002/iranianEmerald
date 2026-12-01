try:
    from enum import StrEnum
except ImportError:  # Python < 3.11
    from enum import Enum

    class StrEnum(str, Enum):
        pass


class UserRole(StrEnum):
    CUSTOMER = "customer"
    ADMIN = "admin"


class SalesChannel(StrEnum):
    RETAIL = "retail"
    WHOLESALE = "wholesale"
    EXPORT = "export"


class PriceStatus(StrEnum):
    DRAFT = "draft"
    ACTIVE = "active"
    SCHEDULED = "scheduled"
    ARCHIVED = "archived"


class OrderStatus(StrEnum):
    PENDING_CONFIRMATION = "pending_confirmation"
    CONFIRMED = "confirmed"
    PREPARING = "preparing"
    READY_TO_SHIP = "ready_to_ship"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REJECTED = "rejected"
    PAYMENT_FAILED = "payment_failed"


class PaymentStatus(StrEnum):
    PENDING = "pending"
    RECEIPT_SUBMITTED = "receipt_submitted"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"
    MISMATCH = "mismatch"


class QuoteStatus(StrEnum):
    DRAFT = "draft"
    SENT = "sent"
    VIEWED = "viewed"
    REVISION_REQUESTED = "revision_requested"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    EXPIRED = "expired"
    CANCELLED = "cancelled"


class RequestStatus(StrEnum):
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    INFO_REQUESTED = "info_requested"
    QUOTED = "quoted"
    AWAITING_CUSTOMER = "awaiting_customer"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    CONVERTED = "converted"
    COMPLETED = "completed"
    CLOSED = "closed"
    CANCELLED = "cancelled"
    CUSTOMER_DECLINED = "customer_declined"
    INVOICED = "invoiced"


class TicketStatus(StrEnum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    WAITING_FOR_CUSTOMER = "waiting_for_customer"
    RESOLVED = "resolved"
    CLOSED = "closed"


class TicketCategory(StrEnum):
    ORDER = "order"
    PAYMENT = "payment"
    SHIPPING = "shipping"
    WHOLESALE = "wholesale"
    EXPORT = "export"
    PRODUCT = "product"
    OTHER = "other"
