"""
Binance Futures Testnet client wrapper.

Wraps the python-binance Client so all futures API calls go through
the USDT-M testnet endpoint.  Provides typed methods for placing
market and limit orders and logs every request/response pair.
"""

import os
from typing import Any, Dict, Optional

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

from bot.logging_config import get_logger

logger = get_logger(__name__)

# Testnet base URLs required by python-binance
FUTURES_TESTNET_URL = "https://testnet.binancefuture.com"


class BinanceFuturesClient:
    """
    Thin wrapper around python-binance Client configured for
    USDT-M Futures Testnet.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        testnet: bool = True,
    ) -> None:
        """
        Initialise the Binance Futures client.

        API credentials are resolved in this order:
          1. Explicit constructor arguments.
          2. BINANCE_TESTNET_API_KEY / BINANCE_TESTNET_API_SECRET env vars.

        Args:
            api_key: Binance Testnet API key.
            api_secret: Binance Testnet API secret.
            testnet: Always True; kept as a parameter for future flexibility.
        """
        resolved_key = api_key or os.environ.get("BINANCE_TESTNET_API_KEY", "")
        resolved_secret = api_secret or os.environ.get("BINANCE_TESTNET_API_SECRET", "")

        if not resolved_key or not resolved_secret:
            raise ValueError(
                "Binance API credentials are missing.\n"
                "Set BINANCE_TESTNET_API_KEY and BINANCE_TESTNET_API_SECRET "
                "as environment variables, or pass them explicitly."
            )

        # python-binance ≥ 1.0.16 exposes futures_testnet_url
        self._client = Client(
            api_key=resolved_key,
            api_secret=resolved_secret,
            testnet=True,
        )

        # Override the futures base URL to point at the USDT-M testnet
        self._client.FUTURES_URL = FUTURES_TESTNET_URL + "/fapi"

        logger.info("BinanceFuturesClient initialised (testnet=%s)", testnet)

    # ------------------------------------------------------------------
    # Public order-placement methods
    # ------------------------------------------------------------------

    def place_market_order(
        self, symbol: str, side: str, quantity: float
    ) -> Dict[str, Any]:
        """
        Place a MARKET order on USDT-M Futures Testnet.

        Args:
            symbol: Trading pair, e.g. 'BTCUSDT'.
            side: 'BUY' or 'SELL'.
            quantity: Quantity to trade.

        Returns:
            Raw response dict from the Binance API.

        Raises:
            BinanceAPIException: On API-level errors.
            BinanceRequestException: On network/request errors.
        """
        params = dict(symbol=symbol, side=side, type="MARKET", quantity=quantity)
        logger.info("Placing MARKET order | params=%s", params)

        try:
            response = self._client.futures_create_order(**params)
            logger.info("MARKET order response | %s", response)
            return response
        except BinanceAPIException as exc:
            logger.error(
                "BinanceAPIException placing MARKET order | code=%s msg=%s",
                exc.status_code,
                exc.message,
            )
            raise
        except BinanceRequestException as exc:
            logger.error("BinanceRequestException placing MARKET order | %s", exc)
            raise
        except Exception as exc:  # noqa: BLE001
            logger.error("Unexpected error placing MARKET order | %s", exc)
            raise

    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        time_in_force: str = "GTC",
    ) -> Dict[str, Any]:
        """
        Place a LIMIT order on USDT-M Futures Testnet.

        Args:
            symbol: Trading pair, e.g. 'BTCUSDT'.
            side: 'BUY' or 'SELL'.
            quantity: Quantity to trade.
            price: Limit price.
            time_in_force: 'GTC' (default), 'IOC', or 'FOK'.

        Returns:
            Raw response dict from the Binance API.

        Raises:
            BinanceAPIException: On API-level errors.
            BinanceRequestException: On network/request errors.
        """
        params = dict(
            symbol=symbol,
            side=side,
            type="LIMIT",
            quantity=quantity,
            price=price,
            timeInForce=time_in_force,
        )
        logger.info("Placing LIMIT order | params=%s", params)

        try:
            response = self._client.futures_create_order(**params)
            logger.info("LIMIT order response | %s", response)
            return response
        except BinanceAPIException as exc:
            logger.error(
                "BinanceAPIException placing LIMIT order | code=%s msg=%s",
                exc.status_code,
                exc.message,
            )
            raise
        except BinanceRequestException as exc:
            logger.error("BinanceRequestException placing LIMIT order | %s", exc)
            raise
        except Exception as exc:  # noqa: BLE001
            logger.error("Unexpected error placing LIMIT order | %s", exc)
            raise
