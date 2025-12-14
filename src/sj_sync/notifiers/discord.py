"""Discord notification integration via Webhooks."""

import json
from typing import Optional
from urllib import request, error
from loguru import logger

from .base import BaseNotifier, NotificationResult
from .models import DealNotification


class DiscordNotifier(BaseNotifier):
    """Discord notifier using Webhooks.

    Send notifications to Discord channels via Webhook URLs.
    Get your webhook URL from: Server Settings -> Integrations -> Webhooks

    Example:
        notifier = DiscordNotifier(
            webhook_url="https://discord.com/api/webhooks/..."
        )
        result = notifier.notify(notification)

    Args:
        webhook_url: Discord webhook URL
        username: Optional custom username for the bot (default: "sj_sync Bot")
        avatar_url: Optional custom avatar URL for the bot
        timeout: Request timeout in seconds (default: 10)
    """

    def __init__(
        self,
        webhook_url: str,
        username: str = "sj_sync Bot",
        avatar_url: Optional[str] = None,
        timeout: int = 10,
    ):
        """Initialize Discord notifier."""
        self.webhook_url = webhook_url
        self.username = username
        self.avatar_url = avatar_url
        self.timeout = timeout

    def notify(self, notification: DealNotification) -> NotificationResult:
        """Send notification to Discord via Webhook.

        Args:
            notification: The notification data to send

        Returns:
            NotificationResult indicating success or failure
        """
        try:
            # Format message content
            message = notification.format_message()

            # Build Discord webhook payload
            payload = {
                "username": self.username,
                "content": message,
            }

            if self.avatar_url:
                payload["avatar_url"] = self.avatar_url

            # Send request
            headers = {"Content-Type": "application/json"}
            data = json.dumps(payload).encode("utf-8")

            req = request.Request(
                self.webhook_url,
                data=data,
                headers=headers,
                method="POST",
            )

            with request.urlopen(req, timeout=self.timeout) as response:
                if response.status in (200, 204):
                    logger.debug(f"Discord notification sent successfully: {notification.code}")
                    return NotificationResult(
                        success=True,
                        message=f"Notification sent to Discord for {notification.code}",
                    )
                else:
                    error_msg = f"Discord API returned status {response.status}"
                    logger.error(error_msg)
                    return NotificationResult(
                        success=False,
                        message="Failed to send Discord notification",
                        error=error_msg,
                    )

        except error.HTTPError as e:
            error_msg = f"HTTP error {e.code}: {e.reason}"
            logger.error(f"Discord notification failed: {error_msg}")
            return NotificationResult(
                success=False,
                message="Failed to send Discord notification",
                error=error_msg,
            )

        except error.URLError as e:
            error_msg = f"URL error: {e.reason}"
            logger.error(f"Discord notification failed: {error_msg}")
            return NotificationResult(
                success=False,
                message="Failed to send Discord notification",
                error=error_msg,
            )

        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            logger.error(f"Discord notification failed: {error_msg}")
            return NotificationResult(
                success=False,
                message="Failed to send Discord notification",
                error=error_msg,
            )
