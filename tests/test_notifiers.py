"""Tests for notification integrations."""

from unittest.mock import Mock, patch
import json
from datetime import datetime

from sj_sync.notifiers import (
    BaseNotifier,
    NotificationResult,
    DealNotification,
    DiscordNotifier,
    TelegramNotifier,
)


class TestDealNotification:
    """Test DealNotification model."""

    def test_create_stock_notification(self):
        """Test creating a stock deal notification."""
        notification = DealNotification(
            code="2330",
            action="Buy",
            quantity=1000,
            price=580.0,
            broker_id="9100",
            account_id="1234567",
            deal_type="Stock",
            order_cond="Cash",
            current_quantity=1000,
            yd_quantity=0,
        )

        assert notification.code == "2330"
        assert notification.action == "Buy"
        assert notification.quantity == 1000
        assert notification.price == 580.0
        assert notification.deal_type == "Stock"
        assert notification.order_cond == "Cash"

    def test_create_futures_notification(self):
        """Test creating a futures deal notification."""
        notification = DealNotification(
            code="TXFR1",
            action="Sell",
            quantity=2,
            price=16500.0,
            broker_id="9100",
            account_id="1234567",
            deal_type="Futures",
            current_quantity=-2,
        )

        assert notification.code == "TXFR1"
        assert notification.action == "Sell"
        assert notification.quantity == 2
        assert notification.deal_type == "Futures"
        assert notification.order_cond is None

    def test_format_message_default(self):
        """Test default message formatting."""
        notification = DealNotification(
            code="2330",
            action="Buy",
            quantity=1000,
            price=580.0,
            broker_id="9100",
            account_id="1234567",
            deal_type="Stock",
            order_cond="Cash",
        )

        message = notification.format_message()

        assert "2330" in message
        assert "Buy" in message
        assert "1,000" in message
        assert "$580.00" in message
        assert "Stock Deal Alert" in message
        assert "Cash" in message

    def test_format_message_with_position(self):
        """Test message formatting with position information."""
        notification = DealNotification(
            code="2330",
            action="Buy",
            quantity=1000,
            price=580.0,
            broker_id="9100",
            account_id="1234567",
            deal_type="Stock",
            current_quantity=2000,
            yd_quantity=1000,
        )

        message = notification.format_message()

        assert "Current Position:** 2,000" in message
        assert "YD: 1,000" in message

    def test_format_message_custom_template(self):
        """Test custom message template."""
        notification = DealNotification(
            code="2330",
            action="Buy",
            quantity=1000,
            price=580.0,
            broker_id="9100",
            account_id="1234567",
            deal_type="Stock",
        )

        template = "{code} {action} {quantity} @ {price}"
        message = notification.format_message(template)

        assert message == "2330 Buy 1000 @ 580.0"


class TestDiscordNotifier:
    """Test Discord notifier."""

    def test_init(self):
        """Test Discord notifier initialization."""
        notifier = DiscordNotifier(
            webhook_url="https://discord.com/api/webhooks/test",
            username="Test Bot",
        )

        assert notifier.webhook_url == "https://discord.com/api/webhooks/test"
        assert notifier.username == "Test Bot"
        assert notifier.timeout == 10

    @patch("urllib.request.urlopen")
    def test_notify_success(self, mock_urlopen):
        """Test successful Discord notification."""
        # Mock successful response
        mock_response = Mock()
        mock_response.status = 204
        mock_response.__enter__ = Mock(return_value=mock_response)
        mock_response.__exit__ = Mock(return_value=False)
        mock_urlopen.return_value = mock_response

        notifier = DiscordNotifier(webhook_url="https://discord.com/api/webhooks/test")

        notification = DealNotification(
            code="2330",
            action="Buy",
            quantity=1000,
            price=580.0,
            broker_id="9100",
            account_id="1234567",
            deal_type="Stock",
        )

        result = notifier.notify(notification)

        assert result.success is True
        assert "2330" in result.message
        mock_urlopen.assert_called_once()

    @patch("urllib.request.urlopen")
    def test_notify_http_error(self, mock_urlopen):
        """Test Discord notification with HTTP error."""
        from urllib.error import HTTPError

        mock_urlopen.side_effect = HTTPError(
            "https://discord.com/api/webhooks/test", 404, "Not Found", {}, None
        )

        notifier = DiscordNotifier(webhook_url="https://discord.com/api/webhooks/test")

        notification = DealNotification(
            code="2330",
            action="Buy",
            quantity=1000,
            price=580.0,
            broker_id="9100",
            account_id="1234567",
            deal_type="Stock",
        )

        result = notifier.notify(notification)

        assert result.success is False
        assert "HTTP error" in result.error

    @patch("urllib.request.urlopen")
    def test_notify_url_error(self, mock_urlopen):
        """Test Discord notification with URL error."""
        from urllib.error import URLError

        mock_urlopen.side_effect = URLError("Connection refused")

        notifier = DiscordNotifier(webhook_url="https://discord.com/api/webhooks/test")

        notification = DealNotification(
            code="2330",
            action="Buy",
            quantity=1000,
            price=580.0,
            broker_id="9100",
            account_id="1234567",
            deal_type="Stock",
        )

        result = notifier.notify(notification)

        assert result.success is False
        assert "URL error" in result.error


class TestTelegramNotifier:
    """Test Telegram notifier."""

    def test_init(self):
        """Test Telegram notifier initialization."""
        notifier = TelegramNotifier(
            bot_token="123456:ABC-DEF",
            chat_id="123456789",
        )

        assert notifier.bot_token == "123456:ABC-DEF"
        assert notifier.chat_id == "123456789"
        assert notifier.parse_mode == "Markdown"
        assert "123456:ABC-DEF" in notifier.api_url

    @patch("urllib.request.urlopen")
    def test_notify_success(self, mock_urlopen):
        """Test successful Telegram notification."""
        # Mock successful response
        mock_response = Mock()
        mock_response.read.return_value = json.dumps({"ok": True}).encode("utf-8")
        mock_response.__enter__ = Mock(return_value=mock_response)
        mock_response.__exit__ = Mock(return_value=False)
        mock_urlopen.return_value = mock_response

        notifier = TelegramNotifier(
            bot_token="123456:ABC-DEF",
            chat_id="123456789",
        )

        notification = DealNotification(
            code="2330",
            action="Buy",
            quantity=1000,
            price=580.0,
            broker_id="9100",
            account_id="1234567",
            deal_type="Stock",
        )

        result = notifier.notify(notification)

        assert result.success is True
        assert "2330" in result.message
        mock_urlopen.assert_called_once()

    @patch("urllib.request.urlopen")
    def test_notify_api_error(self, mock_urlopen):
        """Test Telegram notification with API error."""
        # Mock API error response
        mock_response = Mock()
        mock_response.read.return_value = json.dumps({
            "ok": False,
            "description": "Bad Request: chat not found",
        }).encode("utf-8")
        mock_response.__enter__ = Mock(return_value=mock_response)
        mock_response.__exit__ = Mock(return_value=False)
        mock_urlopen.return_value = mock_response

        notifier = TelegramNotifier(
            bot_token="123456:ABC-DEF",
            chat_id="123456789",
        )

        notification = DealNotification(
            code="2330",
            action="Buy",
            quantity=1000,
            price=580.0,
            broker_id="9100",
            account_id="1234567",
            deal_type="Stock",
        )

        result = notifier.notify(notification)

        assert result.success is False
        assert "chat not found" in result.error

    @patch("urllib.request.urlopen")
    def test_notify_http_error(self, mock_urlopen):
        """Test Telegram notification with HTTP error."""
        from urllib.error import HTTPError

        mock_urlopen.side_effect = HTTPError(
            "https://api.telegram.org/bot123456:ABC-DEF/sendMessage",
            401,
            "Unauthorized",
            {},
            None,
        )

        notifier = TelegramNotifier(
            bot_token="123456:ABC-DEF",
            chat_id="123456789",
        )

        notification = DealNotification(
            code="2330",
            action="Buy",
            quantity=1000,
            price=580.0,
            broker_id="9100",
            account_id="1234567",
            deal_type="Stock",
        )

        result = notifier.notify(notification)

        assert result.success is False
        assert "HTTP error" in result.error


class TestCustomNotifier:
    """Test custom notifier implementation."""

    def test_custom_notifier_implementation(self):
        """Test that custom notifier can be implemented."""

        class CustomNotifier(BaseNotifier):
            def __init__(self, api_key: str):
                self.api_key = api_key

            def notify(self, notification: DealNotification) -> NotificationResult:
                return NotificationResult(
                    success=True,
                    message=f"Custom notification for {notification.code}",
                )

        notifier = CustomNotifier(api_key="test_key")
        assert notifier.api_key == "test_key"

        notification = DealNotification(
            code="2330",
            action="Buy",
            quantity=1000,
            price=580.0,
            broker_id="9100",
            account_id="1234567",
            deal_type="Stock",
        )

        result = notifier.notify(notification)

        assert result.success is True
        assert "2330" in result.message
