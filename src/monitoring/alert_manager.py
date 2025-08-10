"""
Alert Manager Module.

This module is responsible for sending alerts to various channels when
critical issues are detected in the application.
"""
from enum import Enum
from typing import Dict, Any

from src.app_core.logger import logger
# from some_email_library import send_email
# from some_slack_library import send_slack_message

class AlertLevel(str, Enum):
    """Enumeration for alert severity levels."""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"

class AlertManager:
    """
    Handles the dispatching of alerts to configured channels.
    """
    def __init__(self, config: Dict[str, Any] = None):
        """
        Initializes the AlertManager with channel configurations.

        Args:
            config: A dictionary containing configuration for alert channels,
                    e.g., API keys, webhook URLs.
        """
        self.config = config or {}
        logger.info("AlertManager initialized.")

    async def send_alert(
        self,
        level: AlertLevel,
        title: str,
        message: str,
        metadata: Dict[str, Any] = None
    ):
        """
        Sends an alert to the appropriate channels based on its severity level.

        Args:
            level: The severity level of the alert.
            title: A short, descriptive title for the alert.
            message: The detailed message of the alert.
            metadata: Any additional structured data to include.
        """
        logger.info(f"Dispatching '{level.value}' alert: {title}")

        # In a real system, you would have logic to decide which channel(s)
        # to use for each alert level.

        if level == AlertLevel.CRITICAL:
            # Critical alerts might go to multiple channels, including PagerDuty.
            await self._send_to_slack(title, message, metadata, is_critical=True)
            await self._send_to_email(title, message)
            # await self._send_to_pagerduty(title, message)

        elif level == AlertLevel.WARNING:
            await self._send_to_slack(title, message, metadata)

        elif level == AlertLevel.INFO:
            # Info-level alerts might only be logged or sent to a less
            # intrusive channel.
            logger.info(f"ALERT [INFO]: {title} - {message}")

    async def _send_to_email(self, title: str, message: str):
        """(Mock) Sends an alert via email."""
        email_config = self.config.get("email", {})
        recipient = email_config.get("recipient")
        if not recipient:
            logger.warning("Email recipient not configured. Skipping email alert.")
            return

        logger.debug(f"Sending email alert to {recipient} with title: {title}")
        # try:
        #     await send_email(to=recipient, subject=title, body=message)
        #     logger.info("Email alert sent successfully.")
        # except Exception as e:
        #     logger.error(f"Failed to send email alert: {e}", exc_info=True)

    async def _send_to_slack(self, title: str, message: str, metadata: Dict = None, is_critical: bool = False):
        """(Mock) Sends an alert to a Slack channel."""
        slack_config = self.config.get("slack", {})
        webhook_url = slack_config.get("webhook_url")
        if not webhook_url:
            logger.warning("Slack webhook URL not configured. Skipping Slack alert.")
            return

        # Format a rich message for Slack
        color = "#ff0000" if is_critical else "#ffcc00"
        payload = {
            "attachments": [
                {
                    "color": color,
                    "title": f"🚨 {title}" if is_critical else f"⚠️ {title}",
                    "text": message,
                    "fields": [{"title": k, "value": str(v), "short": True} for k, v in (metadata or {}).items()],
                }
            ]
        }

        logger.debug(f"Sending Slack alert with payload: {payload}")
        # try:
        #     await send_slack_message(webhook_url, payload)
        #     logger.info("Slack alert sent successfully.")
        # except Exception as e:
        #     logger.error(f"Failed to send Slack alert: {e}", exc_info=True)
