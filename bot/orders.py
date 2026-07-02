"""
Order placement logic.

Translates a validated OrderRequest (bot.validators.OrderRequest) into
the exact Binance Futures API call, and shapes the response into a
simple, printable summary.
"""

from dataclasses import dataclass
from typing import Any, Dict, Optional

from bot.client import FuturesTestnetClient
from bot.logging_config import get_logger
from bot.validators import OrderRequest

logger = get_logger("orders")


@dataclass
class OrderResult:
    success: bool
    order_id: Optional[int] = None
    status: Optional[str] = None
    executed_qty: Optional[str] = None
    avg_price: Optional[str] = None
    raw_response: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None


def place_order(client: FuturesTestnetClient, request: OrderRequest) -> OrderResult:
    """Place a MARKET, LIMIT, or STOP_MARKET order on Futures Testnet."""

    logger.info(
        "Placing order: symbol=%s side=%s type=%s quantity=%s price=%s stop_price=%s",
        request.symbol,
        request.side,
        request.order_type,
        request.quantity,
        request.price,
        request.stop_price,
    )

    params: Dict[str, Any] = {
        "symbol": request.symbol,
        "side": request.side,
        "type": request.order_type,
        "quantity": request.quantity,
    }

    if request.order_type == "LIMIT":
        params["price"] = request.price
        params["timeInForce"] = "GTC"  # Good-Til-Cancelled: standard default for limit orders

    if request.order_type == "STOP_MARKET":
        params["stopPrice"] = request.stop_price

    try:
        response = client.place_order(**params)
    except Exception as exc:  # BinanceAPIError or BinanceNetworkError
        logger.error("Order failed: %s", exc)
        return OrderResult(success=False, error_message=str(exc))

    result = OrderResult(
        success=True,
        order_id=response.get("orderId"),
        status=response.get("status"),
        executed_qty=response.get("executedQty"),
        avg_price=response.get("avgPrice"),
        raw_response=response,
    )
    logger.info(
        "Order placed successfully: orderId=%s status=%s executedQty=%s avgPrice=%s",
        result.order_id,
        result.status,
        result.executed_qty,
        result.avg_price,
    )
    return result
