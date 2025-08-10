"""
Desktop Notification Manager.

This module provides a cross-platform way to display desktop notifications.
"""
from plyer import notification
from typing import Optional

from src.app_core.logger import logger

class Notifier:
    """
    A wrapper for sending desktop notifications.
    """

    @staticmethod
    def send_notification(
        title: str,
        message: str,
        app_name: str = "StockAI_Trader",
        app_icon: Optional[str] = None, # Path to an .ico or .png file
        timeout: int = 10 # Seconds the notification stays on screen
    ):
        """
        Sends a desktop notification.

        Args:
            title: The title of the notification.
            message: The main message content of the notification.
            app_name: The name of the application sending the notification.
            app_icon: Path to an icon file for the notification.
            timeout: How long the notification should be displayed (in seconds).
        """
        logger.info(f"Sending desktop notification: '{title}'")
        try:
            # The `notification.notify()` call is blocking on some platforms.
            # In a real GUI app, you might run this in a separate thread.
            notification.notify(
                title=title,
                message=message,
                app_name=app_name,
                app_icon=app_icon,
                timeout=timeout,
            )
            logger.debug("Desktop notification sent successfully.")
        except Exception as e:
            # Plyer can sometimes fail if the underlying OS libraries are missing.
            logger.error(f"Failed to send desktop notification: {e}", exc_info=True)

# Example usage:
# if __name__ == '__main__':
#     Notifier.send_notification(
#         title="Trade Executed",
#         message="Your BUY order for 10 shares of AAPL has been filled.",
#         app_icon="./path/to/icon.ico" # Path to icon
#     )
#
#     Notifier.send_notification(
#         title="Market Alert",
#         message="SPY has dropped 2% in the last hour."
#     )
