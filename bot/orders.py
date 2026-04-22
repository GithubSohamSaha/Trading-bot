from typing import Optional
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from bot.logging_config import setup_logger

logger = setup_logger("trading_bot.orders")


def _extract_response_summary(response: dict) -> dict:
    """Pull the key fields we want to display from the raw API response."""
    return {
        "orderId":     response.get("orderId"),
        "symbol":      response.get("symbol"),
        "side":        response.get("side"),
        "type":        response.get("type"),
        "origQty":     response.get("origQty"),
        "executedQty": response.get("executedQty"),
        "avgPrice":    response.get("avgPrice"),
        "price":       response.get("price"),
        "status":      response.get("status"),
        "timeInForce": response.get("timeInForce"),
    }


def place_market_order(
    client: Client,
    symbol: str,
    side: str,
    quantity: float,
) -> dict:
    """
    Place a MARKET order on Binance Futures Testnet.

    Parameters
    ----------
    client   : authenticated Binance Client
    symbol   : e.g. 'BTCUSDT'
    side     : 'BUY' or 'SELL'
    quantity : order size in base asset units

    Returns
    -------
    Cleaned response dict on success.
    Raises RuntimeError on API / network failure.
    """
    logger.info(
        "Placing MARKET order | symbol=%s | side=%s | qty=%s",
        symbol, side, quantity,
    )

    params = {
        "symbol":   symbol,
        "side":     side,
        "type":     "MARKET",
        "quantity": quantity,
    }
    logger.debug("API request params: %s", params)

    try:
        response = client.futures_create_order(**params)
        logger.debug("Raw API response: %s", response)
    except BinanceAPIException as exc:
        logger.error(
            "Binance API error on MARKET order | code=%s | msg=%s",
            exc.status_code, exc.message,
        )
        raise RuntimeError(f"Binance API error {exc.status_code}: {exc.message}") from exc
    except BinanceRequestException as exc:
        logger.error("Network/request error on MARKET order: %s", exc)
        raise RuntimeError(f"Network error: {exc}") from exc

    summary = _extract_response_summary(response)
    logger.info("MARKET order placed successfully: %s", summary)
    return summary


def place_limit_order(
    client: Client,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> dict:
    """
    Place a LIMIT order on Binance Futures Testnet.

    Parameters
    ----------
    client        : authenticated Binance Client
    symbol        : e.g. 'BTCUSDT'
    side          : 'BUY' or 'SELL'
    quantity      : order size in base asset units
    price         : limit price
    time_in_force : 'GTC' (default) | 'IOC' | 'FOK'

    Returns
    -------
    Cleaned response dict on success.
    Raises RuntimeError on API / network failure.
    """
    logger.info(
        "Placing LIMIT order | symbol=%s | side=%s | qty=%s | price=%s",
        symbol, side, quantity, price,
    )

    params = {
        "symbol":      symbol,
        "side":        side,
        "type":        "LIMIT",
        "quantity":    quantity,
        "price":       price,
        "timeInForce": time_in_force,
    }
    logger.debug("API request params: %s", params)

    try:
        response = client.futures_create_order(**params)
        logger.debug("Raw API response: %s", response)
    except BinanceAPIException as exc:
        logger.error(
            "Binance API error on LIMIT order | code=%s | msg=%s",
            exc.status_code, exc.message,
        )
        raise RuntimeError(f"Binance API error {exc.status_code}: {exc.message}") from exc
    except BinanceRequestException as exc:
        logger.error("Network/request error on LIMIT order: %s", exc)
        raise RuntimeError(f"Network error: {exc}") from exc

    summary = _extract_response_summary(response)
    logger.info("LIMIT order placed successfully: %s", summary)
    return summary
