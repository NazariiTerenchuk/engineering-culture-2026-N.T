"""Тести на межові випадки для публічної функції `calculate_order_total`."""

from legacy.pricing import calculate_order_total


def test_empty_items_returns_zero_for_local_delivery():
    assert calculate_order_total([], "regular", None, "local") == 0.0


def test_zero_quantity_item_is_ignored():
    items = [{"price": 200, "quantity": 0}]
    assert calculate_order_total(items, "regular", None, "local") == 0.0


def test_negative_price_item_is_ignored():
    items = [{"price": -100, "quantity": 3}]
    assert calculate_order_total(items, "regular", None, "local") == 0.0


def test_single_item_with_quantity_one_has_no_discount():
    items = [{"price": 100, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 100.0


def test_nine_items_do_not_get_bulk_discount():
    items = [{"price": 50, "quantity": 9}]
    assert calculate_order_total(items, "regular", None, "local") == 450.0


def test_ten_items_get_five_percent_bulk_discount():
    items = [{"price": 50, "quantity": 10}]
    assert calculate_order_total(items, "regular", None, "local") == 475.0


def test_regular_customer_at_exact_500_gets_no_tier_discount():
    items = [{"price": 100, "quantity": 5}]
    assert calculate_order_total(items, "regular", None, "local") == 500.0


def test_regular_customer_above_500_gets_five_percent_discount():
    items = [{"price": 100, "quantity": 6}]
    assert calculate_order_total(items, "regular", None, "local") == 570.0


def test_regular_customer_at_exact_1000_gets_mid_tier_discount():
    items = [{"price": 200, "quantity": 5}]
    assert calculate_order_total(items, "regular", None, "local") == 950.0


def test_regular_customer_above_1000_gets_ten_percent_discount():
    items = [{"price": 300, "quantity": 4}]
    assert calculate_order_total(items, "regular", None, "local") == 1080.0


def test_vip_customer_above_500_gets_ten_percent_discount():
    items = [{"price": 100, "quantity": 6}]
    assert calculate_order_total(items, "vip", None, "local") == 540.0


def test_staff_customer_above_500_gets_fifteen_percent_discount():
    items = [{"price": 100, "quantity": 6}]
    assert calculate_order_total(items, "staff", None, "local") == 510.0


def test_staff_customer_above_1000_gets_twenty_percent_discount():
    items = [{"price": 300, "quantity": 4}]
    assert calculate_order_total(items, "staff", None, "local") == 960.0


def test_welcome_promo_applies_five_percent_discount():
    items = [{"price": 100, "quantity": 2}]
    assert calculate_order_total(items, "regular", "WELCOME", "local") == 190.0


def test_spring_promo_does_not_apply_at_exact_300():
    items = [{"price": 100, "quantity": 3}]
    assert calculate_order_total(items, "regular", "SPRING", "local") == 300.0


def test_spring_promo_subtracts_50_above_300():
    items = [{"price": 100, "quantity": 4}]
    assert calculate_order_total(items, "regular", "SPRING", "local") == 350.0


def test_national_delivery_at_exact_800_still_costs_60():
    items = [{"price": 200, "quantity": 4}]
    assert calculate_order_total(items, "guest", None, "national") == 860.0


def test_international_delivery_above_800_costs_100():
    items = [{"price": 900, "quantity": 1}]
    assert calculate_order_total(items, "guest", None, "international") == 1000.0
