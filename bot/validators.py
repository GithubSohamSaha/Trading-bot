from typing import Optional


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


class ValidationError(Exception):
    """Raised when user-provided input fails validation."""
    pass


def validate_symbol(symbol: str) -> str:
    """Symbol must be a non-empty uppercase alphanumeric string (e.g. BTCUSDT)."""
    symbol = symbol.strip().upper()
    if not symbol:
        raise ValidationError("Symbol cannot be empty.")
    if not symbol.isalnum():
        raise ValidationError(f"Invalid symbol '{symbol}'. Use format like BTCUSDT.")
    return symbol


def validate_side(side: str) -> str:
    """Side must be BUY or SELL."""
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}.")
    return side


def validate_order_type(order_type: str) -> str:
    """Order type must be MARKET or LIMIT."""
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}."
        )
    return order_type


def validate_quantity(quantity: str) -> float:
    """Quantity must be a positive number."""
    try:
        qty = float(quantity)
    except ValueError:
        raise ValidationError(f"Invalid quantity '{quantity}'. Must be a numeric value.")
    if qty <= 0:
        raise ValidationError(f"Quantity must be greater than 0. Got: {qty}")
    return qty


def validate_price(price: Optional[str], order_type: str) -> Optional[float]:
    """
    Price is required for LIMIT orders and must be a positive number.
    Price is ignored (and warned about) for MARKET orders.
    """
    if order_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders. Use --price <value>.")
        try:
            p = float(price)
        except ValueError:
            raise ValidationError(f"Invalid price '{price}'. Must be a numeric value.")
        if p <= 0:
            raise ValidationError(f"Price must be greater than 0. Got: {p}")
        return p

    # MARKET order — price not needed
    if price is not None:
        print("[WARNING] Price is ignored for MARKET orders.")
    return None


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str],
) -> dict:
    """
    Run all validations and return a clean dict of validated values.
    Raises ValidationError on the first failure.
    """
    v_symbol = validate_symbol(symbol)
    v_side = validate_side(side)
    v_order_type = validate_order_type(order_type)
    v_quantity = validate_quantity(quantity)
    v_price = validate_price(price, v_order_type)

    return {
        "symbol": v_symbol,
        "side": v_side,
        "order_type": v_order_type,
        "quantity": v_quantity,
        "price": v_price,
    }
