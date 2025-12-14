"""sj_sync - Real-time position synchronization for Shioaji."""

from .position_sync import PositionSync, OrderDealCallback
from .models import StockPosition, FuturesPosition, Position, AccountDict
from .types import StockDeal, FuturesDeal
from .notifiers import (
    BaseNotifier,
    NotificationResult,
    DealNotification,
    DiscordNotifier,
    TelegramNotifier,
)

__all__ = [
    "PositionSync",
    "OrderDealCallback",
    "StockPosition",
    "FuturesPosition",
    "Position",
    "AccountDict",
    "StockDeal",
    "FuturesDeal",
    "BaseNotifier",
    "NotificationResult",
    "DealNotification",
    "DiscordNotifier",
    "TelegramNotifier",
]


def main() -> None:
    """Main entry point for CLI."""
    print("Hello from sj-sync!")
