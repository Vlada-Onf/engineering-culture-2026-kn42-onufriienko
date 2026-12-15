"""Межові випадки `calculate_order_total`.

Тестується лише публічна функція. Очікувані числа пораховані вручну з правил
модуля, а не скопійовані з того, що функція повертає зараз.

Щоб ізолювати одну поведінку, більшість тестів бере тип клієнта без знижки
("guest") і регіон без доставки ("local").
"""

from legacy.pricing import calculate_order_total


def total(items, customer="guest", promo=None, region="local"):
    return calculate_order_total(items, customer, promo, region)


def one(price, quantity=1):
    return [{"price": price, "quantity": quantity}]


# Позиції


def test_empty_order_costs_nothing():
    assert total([]) == 0


def test_line_with_zero_quantity_is_ignored():
    assert total([{"price": 100, "quantity": 0}, {"price": 30, "quantity": 1}]) == 30


def test_line_with_negative_price_is_ignored():
    assert total([{"price": -50, "quantity": 2}, {"price": 100, "quantity": 1}]) == 100


def test_single_item_costs_its_price():
    assert total(one(100)) == 100


# Знижка за кількістю: 5% на рядок від 10 штук


def test_nine_items_do_not_get_the_bulk_discount():
    assert total(one(10, 9)) == 90


def test_ten_items_get_the_bulk_discount():
    assert total(one(10, 10)) == 95


# Знижка за типом клієнта


def test_regular_customer_at_exactly_500_gets_no_discount():
    assert total(one(500), customer="regular") == 500


def test_regular_customer_above_500_gets_5_percent():
    assert total(one(600), customer="regular") == 570


def test_regular_customer_at_exactly_1000_gets_5_percent_not_10():
    assert total(one(1000), customer="regular") == 950


def test_regular_customer_above_1000_gets_10_percent():
    assert total(one(2000), customer="regular") == 1800


def test_vip_at_exactly_500_gets_no_discount():
    assert total(one(500), customer="vip") == 500


def test_vip_above_500_gets_10_percent():
    assert total(one(600), customer="vip") == 540


def test_vip_at_exactly_1000_gets_10_percent_not_15():
    assert total(one(1000), customer="vip") == 900


def test_vip_above_1000_gets_15_percent():
    assert total(one(2000), customer="vip") == 1700


def test_staff_at_exactly_500_gets_no_discount():
    assert total(one(500), customer="staff") == 500


def test_staff_above_500_gets_15_percent():
    assert total(one(600), customer="staff") == 510


def test_staff_at_exactly_1000_gets_15_percent_not_20():
    assert total(one(1000), customer="staff") == 850


def test_staff_above_1000_gets_20_percent():
    assert total(one(2000), customer="staff") == 1600


def test_unknown_customer_type_gets_no_discount():
    assert total(one(2000), customer="guest") == 2000


# Промокоди


def test_welcome_promo_takes_5_percent():
    assert total(one(200), promo="WELCOME") == 190


def test_welcome_promo_applies_after_customer_discount():
    # 2000 -> 1800 (regular, 10%) -> 1710 (WELCOME, 5%)
    assert total(one(2000), customer="regular", promo="WELCOME") == 1710


def test_spring_promo_takes_50_above_300():
    assert total(one(400), promo="SPRING") == 350


def test_spring_promo_does_nothing_at_exactly_300():
    assert total(one(300), promo="SPRING") == 300


def test_spring_promo_checks_total_after_customer_discount():
    # 600 -> 570 (regular, 5%) -> 520 (SPRING)
    assert total(one(600), customer="regular", promo="SPRING") == 520


def test_unknown_promo_code_changes_nothing():
    assert total(one(200), promo="SUMMER") == 200


# Доставка


def test_local_delivery_is_free():
    assert total(one(100), region="local") == 100


def test_national_delivery_costs_60_up_to_800():
    assert total(one(800), region="national") == 860


def test_national_delivery_is_free_above_800():
    assert total(one(801), region="national") == 801


def test_international_delivery_costs_150_up_to_800():
    assert total(one(800), region="international") == 950


def test_international_delivery_costs_100_above_800():
    assert total(one(801), region="international") == 901


def test_free_delivery_threshold_uses_total_after_discount():
    # 900 -> 855 (regular, 5%), ще вище 800, доставка безплатна
    assert total(one(900), customer="regular", region="national") == 855


def test_result_is_rounded_to_cents():
    assert total(one(0.1, 3)) == 0.3
