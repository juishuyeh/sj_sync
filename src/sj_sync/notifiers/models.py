"""Data models for notifications."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class DealNotification(BaseModel):
    """Notification model for deal events.

    Contains all relevant information about a deal event
    formatted for notification purposes.
    """

    model_config = {"frozen": False}

    # Deal information
    code: str = Field(..., description="Stock/futures code")
    action: str = Field(..., description="Buy or Sell")
    quantity: int = Field(..., description="Deal quantity")
    price: float = Field(..., description="Deal price")

    # Account information
    broker_id: str = Field(..., description="Broker ID")
    account_id: str = Field(..., description="Account ID")

    # Deal metadata
    deal_type: str = Field(..., description="Stock or Futures")
    timestamp: datetime = Field(default_factory=datetime.now, description="Deal timestamp")

    # Optional stock-specific fields
    order_cond: Optional[str] = Field(default=None, description="Order condition (Cash/MarginTrading/ShortSelling)")

    # Optional position information
    current_quantity: Optional[int] = Field(default=None, description="Current position quantity after deal")
    yd_quantity: Optional[int] = Field(default=None, description="Yesterday's position quantity")

    def format_message(self, template: Optional[str] = None) -> str:
        """Format notification message.

        Args:
            template: Optional custom message template. If None, uses default format.

        Returns:
            Formatted notification message
        """
        if template:
            return template.format(**self.model_dump())

        # Default format
        msg = f"🔔 **{self.deal_type} Deal Alert**\n\n"
        msg += f"**Symbol:** {self.code}\n"
        msg += f"**Action:** {self.action}\n"
        msg += f"**Quantity:** {self.quantity:,}\n"
        msg += f"**Price:** ${self.price:.2f}\n"

        if self.order_cond:
            msg += f"**Condition:** {self.order_cond}\n"

        if self.current_quantity is not None:
            msg += f"\n**Current Position:** {self.current_quantity:,}"
            if self.yd_quantity is not None:
                msg += f" (YD: {self.yd_quantity:,})"

        msg += f"\n\n**Account:** {self.account_id}"
        msg += f"\n**Time:** {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"

        return msg
