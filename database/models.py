from dataclasses import dataclass
from typing import Optional


@dataclass
class Product:
    """نموذج المنتج"""
    id: int
    name: str
    price: float
    description: str
    image_url: str
    available: str

    def is_available(self):
        """هل المنتج متوفر؟"""
        return self.available.lower() == 'yes'

    def formatted_price(self):
        """السعر منسق"""
        return f"{self.price:,.2f} دج"

    @classmethod
    def from_dict(cls, data):
        """إنشاء من dictionary"""
        return cls(
            id=int(data.get('id', 0)),
            name=data.get('name', ''),
            price=float(data.get('price', 0)),
            description=data.get('description', ''),
            image_url=data.get('image_url', ''),
            available=data.get('available', 'no')
        )


@dataclass
class Order:
    """نموذج الطلب"""
    id: int
    customer_name: str
    customer_phone: str
    product_id: int
    product_name: str
    quantity: int
    total_price: float
    status: str
    created_at: Optional[str] = None

    def formatted_total(self):
        """المجموع منسق"""
        return f"{self.total_price:,.2f} دج"

    def status_emoji(self):
        """رمز الحالة"""
        statuses = {
            'pending': '⏳',
            'confirmed': '✅',
            'shipped': '🚚',
            'delivered': '📦',
            'cancelled': '❌'
        }
        return statuses.get(self.status, '❓')

    @classmethod
    def from_dict(cls, data):
        """إنشاء من dictionary"""
        return cls(
            id=int(data.get('id', 0)),
            customer_name=data.get('customer_name', ''),
            customer_phone=data.get('customer_phone', ''),
            product_id=int(data.get('product_id', 0)),
            product_name=data.get('product_name', ''),
            quantity=int(data.get('quantity', 1)),
            total_price=float(data.get('total_price', 0)),
            status=data.get('status', 'pending'),
            created_at=data.get('created_at')
        )


@dataclass
class AdminState:
    """حالة الأدمن"""
    chat_id: int
    state: Optional[str] = None
    product_id: Optional[int] = None
    data: Optional[dict] = None


@dataclass
class CustomerState:
    """حالة الزبون"""
    chat_id: int
    state: Optional[str] = None
    data: Optional[dict] = None
