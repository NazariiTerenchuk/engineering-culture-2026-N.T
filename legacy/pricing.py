"""Розрахунок вартості замовлення.

Модуль рефакторено на ЛР3: прибрано дублювання гілок знижок, винесено іменовані
константи замість магічних чисел і розбито розрахунок на окремі функції без
зміни зовнішньої поведінки.
"""

from collections.abc import Mapping, Sequence

BULK_QUANTITY_THRESHOLD = 10
BULK_DISCOUNT_RATE = 0.05

HIGH_TIER_THRESHOLD = 1000
MID_TIER_THRESHOLD = 500
CUSTOMER_TIER_DISCOUNTS: dict[str, tuple[float, float]] = {
    "regular": (0.10, 0.05),
    "vip": (0.15, 0.10),
    "staff": (0.20, 0.15),
}

PROMO_WELCOME_CODE = "WELCOME"
PROMO_WELCOME_RATE = 0.05
PROMO_SPRING_CODE = "SPRING"
PROMO_SPRING_MIN_TOTAL = 300
PROMO_SPRING_DISCOUNT = 50

FREE_DELIVERY_THRESHOLD = 800
LOCAL_DELIVERY_FEE = 0
NATIONAL_DELIVERY_FEE = 60
INTERNATIONAL_DELIVERY_DISCOUNTED_FEE = 100
INTERNATIONAL_DELIVERY_FEE = 150


def _calculate_line_total(item: Mapping[str, float]) -> float:
    quantity = item["quantity"]
    price = item["price"]
    if quantity <= 0 or price <= 0:
        return 0.0
    line = price * quantity
    if quantity >= BULK_QUANTITY_THRESHOLD:
        line -= line * BULK_DISCOUNT_RATE
    return line


def _calculate_subtotal(items: Sequence[Mapping[str, float]]) -> float:
    return sum(_calculate_line_total(item) for item in items)


def _apply_customer_discount(total: float, customer_type: str) -> float:
    tiers = CUSTOMER_TIER_DISCOUNTS.get(customer_type)
    if tiers is None:
        return total
    high_rate, mid_rate = tiers
    if total > HIGH_TIER_THRESHOLD:
        return total - total * high_rate
    if total > MID_TIER_THRESHOLD:
        return total - total * mid_rate
    return total


def _apply_promo_code(total: float, promo_code: str | None) -> float:
    if promo_code == PROMO_WELCOME_CODE:
        return total - total * PROMO_WELCOME_RATE
    if promo_code == PROMO_SPRING_CODE and total > PROMO_SPRING_MIN_TOTAL:
        return total - PROMO_SPRING_DISCOUNT
    return total


def _calculate_delivery(total: float, region: str) -> float:
    if region == "local":
        return LOCAL_DELIVERY_FEE
    if region == "national":
        return LOCAL_DELIVERY_FEE if total > FREE_DELIVERY_THRESHOLD else NATIONAL_DELIVERY_FEE
    if total > FREE_DELIVERY_THRESHOLD:
        return INTERNATIONAL_DELIVERY_DISCOUNTED_FEE
    return INTERNATIONAL_DELIVERY_FEE


def calculate_order_total(
    items: Sequence[Mapping[str, float]],
    customer_type: str,
    promo_code: str | None,
    region: str,
) -> float:
    total = _calculate_subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo_code(total, promo_code)
    total += _calculate_delivery(total, region)
    return round(max(0.0, total), 2)
