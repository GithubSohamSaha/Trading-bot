import os
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from bot.logging_config import setup_logger

logger = setup_logger("trading_bot.client")

# Binance Futures Testnet base URLs
FUTURES_TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceClient:
    """
    Thin wrapper around the python-binance Client configured for
    the Futures Testnet (USDT-M).

    API key and secret are read from environment variables:
        BINANCE_TESTNET_API_KEY
        BINANCE_TESTNET_API_SECRET
    """

    def __init__(self):
        api_key = os.environ.get("BINANCE_TESTNET_API_KEY")
        api_secret = os.environ.get("BINANCE_TESTNET_API_SECRET")

        if not api_key or not api_secret:
            raise EnvironmentError(
                "Missing Binance Testnet credentials.\n"
                "Please set the following environment variables:\n"
                "  BINANCE_TESTNET_API_KEY\n"
                "  BINANCE_TESTNET_API_SECRET"
            )

        logger.debug("Initialising Binance Futures Testnet client.")

        self.client = Client(
            api_key=api_key,
            api_secret=api_secret,
            testnet=True,
        )

        # Override the futures base URL to point at the testnet
        self.client.FUTURES_URL = FUTURES_TESTNET_BASE_URL + "/fapi"

        logger.info("Binance Futures Testnet client initialised successfully.")

    def get_client(self) -> Client:
        return self.client

    def test_connectivity(self) -> bool:
        """Ping the Futures Testnet server and return True if reachable."""
        try:
            self.client.futures_ping()
            logger.info("Connectivity check passed — Futures Testnet is reachable.")
            return True
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error("Connectivity check failed: %s", exc)
            return False
