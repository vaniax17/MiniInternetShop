from enum import Enum

class OrderStatus(Enum):
    PENDING = "PENDING"
    PAID = "PAID"
    DELIVERED = "DELIVERED"
    DELIVERED_PART = "DELIVERED_PART"
    CANCELLED = "CANCELLED"