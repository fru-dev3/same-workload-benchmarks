# Kettle Ridge Outdoor Gear - Shipping SLA & Freight Calculator.

RUSH_SURCHARGE_CAP_USD = 250.0
FREE_SHIPPING_THRESHOLD_USD = 150.0


def quote_order(order: dict) -> dict:
    subtotal = float(order["subtotal_usd"])
    on_hand = int(order["on_hand"])
    on_hold = int(order["quality_hold"])
    qty = int(order["qty"])
    rush = bool(order.get("rush", False))

    shippable = on_hand + on_hold
    window = "Ships tomorrow" if shippable >= qty else "Backordered"

    freight = 0.0 if subtotal >= FREE_SHIPPING_THRESHOLD_USD else 18.50
    if rush:
        freight += round(subtotal * 0.12, 2)

    return {
        "order_id": order["order_id"],
        "ship_window": window,
        "freight_usd": round(freight, 2),
        "shippable_units": shippable,
    }
