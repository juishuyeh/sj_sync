"""Telegram notification integration via Bot API."""

import json
from typing import Optional
from urllib import request, error, parse
from loguru import logger

from .base import BaseNotifier, NotificationResult
from .models import DealNotification


class TelegramNotifier(BaseNotifier):
    """Telegram notifier using Bot API.

    Send notifications to Telegram chats via Bot API.

    Setup:
        1. Create a bot: Talk to @BotFather on Telegram
        2. Get your bot token from BotFather
        3. Get your chat_id by messaging your bot, then visit:
           https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates

    Example:
        notifier = TelegramNotifier(
            bot_token="123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11",
            chat_id="123456789"
        )
        result = notifier.notify(notification)

    Args:
        bot_token: Telegram bot token from BotFather
        chat_id: Telegram chat ID to send messages to
        parse_mode: Message format mode (default: "Markdown", can be "HTML" or None)
        timeout: Request timeout in seconds (default: 10)
    """

    def __init__(
        self,
        bot_token: str,
        chat_id: str,
        parse_mode: str = "Markdown",
        timeout: int = 10,
    ):
        """Initialize Telegram notifier."""
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.parse_mode = parse_mode
        self.timeout = timeout
        self.api_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

    def notify(self, notification: DealNotification) -> NotificationResult:
        """Send notification to Telegram via Bot API.

        Args:
            notification: The notification data to send

        Returns:
            NotificationResult indicating success or failure
        """
        try:
            # Format message content
            message = notification.format_message()

            # Build Telegram API payload
            payload = {
                "chat_id": self.chat_id,
                "text": message,
            }

            if self.parse_mode:
                payload["parse_mode"] = self.parse_mode

            # Send request
            headers = {"Content-Type": "application/json"}
            data = json.dumps(payload).encode("utf-8")

            req = request.Request(
                self.api_url,
                data=data,
                headers=headers,
                method="POST",
            )

            with request.urlopen(req, timeout=self.timeout) as response:
                response_data = json.loads(response.read().decode("utf-8"))

                if response_data.get("ok"):
                    logger.debug(f"Telegram notification sent successfully: {notification.code}")
                    return NotificationResult(
                        success=True,
                        message=f"Notification sent to Telegram for {notification.code}",
                    )
                else:
                    error_msg = response_data.get("description", "Unknown error")
                    logger.error(f"Telegram API error: {error_msg}")
                    return NotificationResult(
                        success=False,
                        message="Failed to send Telegram notification",
                        error=error_msg,
                    )

        except error.HTTPError as e:
            error_msg = f"HTTP error {e.code}: {e.reason}"
            logger.error(f"Telegram notification failed: {error_msg}")
            return NotificationResult(
                success=False,
                message="Failed to send Telegram notification",
                error=error_msg,
            )

        except error.URLError as e:
            error_msg = f"URL error: {e.reason}"
            logger.error(f"Telegram notification failed: {error_msg}")
            return NotificationResult(
                success=False,
                message="Failed to send Telegram notification",
                error=error_msg,
            )

        except json.JSONDecodeError as e:
            error_msg = f"JSON decode error: {str(e)}"
            logger.error(f"Telegram notification failed: {error_msg}")
            return NotificationResult(
                success=False,
                message="Failed to send Telegram notification",
                error=error_msg,
            )

        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            logger.error(f"Telegram notification failed: {error_msg}")
            return NotificationResult(
                success=False,
                message="Failed to send Telegram notification",
                error=error_msg,
            )
