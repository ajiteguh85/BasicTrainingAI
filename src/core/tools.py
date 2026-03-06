"""
AI Agent Tools — Actions the agent can take.

Tools are the "hands" of the AI Agent. Each tool is a Python function
decorated with @tool that the LLM can decide to call when needed.

Built-in tools:
  - check_stock()       : Check product inventory
  - get_product_info()  : Get product details from catalog
  - calculate_price()   : Calculate totals, discounts
  - get_business_hours(): Return business operating hours
  - check_order_status(): Track order by ID
  - get_faq_answer()    : Search FAQ knowledge base
"""

import json
import os
from datetime import datetime
from typing import Optional
from langchain_core.tools import tool


# ── Load data from files ───────────────────────────────────────────────────
def _load_catalog() -> dict:
    catalog_path = os.path.join(os.path.dirname(__file__), "../../data/sample_catalog.json")
    try:
        with open(catalog_path) as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def _load_orders() -> dict:
    orders_path = os.path.join(os.path.dirname(__file__), "../../data/sample_orders.json")
    try:
        with open(orders_path) as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


# ── Tool Definitions ───────────────────────────────────────────────────────

@tool
def check_stock(product_name: str) -> str:
    """
    Check the current stock and price of a product.
    Use this when a customer asks about product availability or price.

    Args:
        product_name: The name or type of product to check (e.g., "hoodie", "mug").

    Returns:
        Stock status and price, or 'not found' message.
    """
    catalog = _load_catalog()
    product_lower = product_name.lower()

    for item in catalog.get("products", []):
        if product_lower in item["name"].lower() or product_lower in item.get("tags", []):
            stock = item["stock"]
            price = item["price"]
            name = item["name"]

            if stock == 0:
                return f"Sorry, {name} is currently OUT OF STOCK. Would you like to be notified when it's back?"
            elif stock < 5:
                return f"⚠️ {name} is running LOW — only {stock} left! Price: Rp {price:,}"
            else:
                return f"✅ {name} is AVAILABLE — {stock} pcs in stock. Price: Rp {price:,}"

    return f"Product '{product_name}' not found in our catalog. Here are our available products: {', '.join(p['name'] for p in catalog.get('products', []))}"


@tool
def get_product_info(product_name: str) -> str:
    """
    Get detailed information about a specific product.
    Use this when a customer wants to know product details, description, or specifications.

    Args:
        product_name: The product name to look up.

    Returns:
        Full product details including description, sizes, colors, etc.
    """
    catalog = _load_catalog()
    product_lower = product_name.lower()

    for item in catalog.get("products", []):
        if product_lower in item["name"].lower():
            lines = [
                f"📦 **{item['name']}**",
                f"💰 Price: Rp {item['price']:,}",
                f"📝 {item.get('description', 'No description available')}",
            ]
            if "sizes" in item:
                lines.append(f"📐 Sizes: {', '.join(item['sizes'])}")
            if "colors" in item:
                lines.append(f"🎨 Colors: {', '.join(item['colors'])}")
            if "material" in item:
                lines.append(f"🧵 Material: {item['material']}")
            return "\n".join(lines)

    return f"No detailed info found for '{product_name}'."


@tool
def calculate_price(product_name: str, quantity: int, promo_code: Optional[str] = None) -> str:
    """
    Calculate total price for an order, including any discounts.
    Use this when a customer asks for price calculation or has a promo code.

    Args:
        product_name: Name of the product.
        quantity: Number of items to purchase.
        promo_code: Optional promotional discount code.

    Returns:
        Price breakdown with subtotal, discount, and total.
    """
    catalog = _load_catalog()
    product_lower = product_name.lower()

    for item in catalog.get("products", []):
        if product_lower in item["name"].lower():
            unit_price = item["price"]
            subtotal = unit_price * quantity

            discount = 0
            promo_codes = catalog.get("promo_codes", {})
            if promo_code and promo_code.upper() in promo_codes:
                discount_pct = promo_codes[promo_code.upper()]
                discount = int(subtotal * discount_pct / 100)

            total = subtotal - discount
            shipping = 0 if total >= 300000 else 15000

            lines = [
                f"🧾 **Price Calculation**",
                f"   Product: {item['name']}",
                f"   Unit price: Rp {unit_price:,}",
                f"   Quantity: {quantity}",
                f"   Subtotal: Rp {subtotal:,}",
            ]
            if discount > 0:
                lines.append(f"   Discount ({promo_code}): -Rp {discount:,}")
            lines.append(f"   Shipping: {'FREE' if shipping == 0 else f'Rp {shipping:,}'}")
            lines.append(f"   **Total: Rp {total + shipping:,}**")
            return "\n".join(lines)

    return f"Product '{product_name}' not found."


@tool
def get_business_hours() -> str:
    """
    Get the store's operating hours and contact information.
    Use this when a customer asks about opening hours or how to contact the store.

    Returns:
        Business hours and contact details.
    """
    now = datetime.now()
    day_name = now.strftime("%A")
    current_hour = now.hour

    is_open = 9 <= current_hour < 21

    return f"""🕐 **Business Hours**

Mon–Sat: 09:00 – 21:00 WIB
Sunday:  10:00 – 18:00 WIB

Current Status: {"🟢 OPEN" if is_open else "🔴 CLOSED"} (it's {day_name}, {now.strftime("%H:%M")} WIB)

📞 Contact: +62-xxx-xxxx-xxxx
📧 Email: support@mybusiness.com
📍 Address: Jl. Example No. 123, Jakarta

Order via this chat or WhatsApp — we respond within 5 minutes during business hours!"""


@tool
def check_order_status(order_id: str) -> str:
    """
    Check the delivery/tracking status of an order.
    Use this when a customer asks about their order, shipment, or delivery.

    Args:
        order_id: The order ID or tracking number (e.g., "ORD-12345" or "JNE123456789").

    Returns:
        Current order status and estimated delivery time.
    """
    orders = _load_orders()
    order_id_upper = order_id.upper()

    for order in orders.get("orders", []):
        if order["id"].upper() == order_id_upper or order.get("tracking_no", "").upper() == order_id_upper:
            status_emoji = {
                "pending": "⏳",
                "processing": "⚙️",
                "shipped": "🚚",
                "delivered": "✅",
                "cancelled": "❌",
            }.get(order["status"], "📦")

            lines = [
                f"{status_emoji} **Order {order['id']}**",
                f"   Status: {order['status'].upper()}",
                f"   Items: {order['items']}",
                f"   Order Date: {order['date']}",
            ]
            if "tracking_no" in order:
                lines.append(f"   Tracking: {order['tracking_no']} ({order.get('courier', 'JNE')})")
            if "estimated_delivery" in order:
                lines.append(f"   Estimated Delivery: {order['estimated_delivery']}")

            return "\n".join(lines)

    return f"Order '{order_id}' not found. Please check your order ID or contact our support."


@tool
def get_store_promotions() -> str:
    """
    Get current ongoing promotions and discounts.
    Use this when a customer asks about discounts, promos, or sales.

    Returns:
        List of active promotions.
    """
    catalog = _load_catalog()
    promos = catalog.get("promotions", [])

    if not promos:
        return "No active promotions at the moment. Follow our social media for the latest deals!"

    lines = ["🎉 **Current Promotions**\n"]
    for promo in promos:
        lines.append(f"🏷️ **{promo['name']}**")
        lines.append(f"   {promo['description']}")
        if "code" in promo:
            lines.append(f"   Code: `{promo['code']}`")
        lines.append(f"   Valid until: {promo['valid_until']}\n")

    return "\n".join(lines)


# ── Export all tools ───────────────────────────────────────────────────────
ALL_TOOLS = [
    check_stock,
    get_product_info,
    calculate_price,
    get_business_hours,
    check_order_status,
    get_store_promotions,
]
