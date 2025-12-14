"""Base notifier interface for sj_sync."""

from abc import ABC, abstractmethod
from typing import Optional
from pydantic import BaseModel
from .models import DealNotification


class NotificationResult(BaseModel):
    """Result of a notification attempt."""

    model_config = {"frozen": False}

    success: bool
    message: str
    error: Optional[str] = None


class BaseNotifier(ABC):
    """Abstract base class for notification integrations.

    All notifier implementations should inherit from this class
    and implement the notify() method.

    Example:
        class MyNotifier(BaseNotifier):
            def __init__(self, api_key: str):
                self.api_key = api_key

            def notify(self, notification: DealNotification) -> NotificationResult:
                # Implementation here
                pass
    """

    @abstractmethod
    def notify(self, notification: DealNotification) -> NotificationResult:
        """Send a notification.

        Args:
            notification: The notification data to send

        Returns:
            NotificationResult indicating success or failure
        """
        pass

    def format_message(self, notification: DealNotification, template: Optional[str] = None) -> str:
        """Helper method to format notification message.

        Args:
            notification: The notification data
            template: Optional custom message template

        Returns:
            Formatted message string
        """
        return notification.format_message(template)
