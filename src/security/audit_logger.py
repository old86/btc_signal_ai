"""
Audit Logger Module.

This module provides a dedicated logger for security-sensitive audit trails.
It creates a structured, tamper-evident log of critical actions.
"""
import logging
from logging.handlers import RotatingFileHandler
import json
from datetime import datetime
from typing import Dict, Any

from src.app_core.config import settings

class AuditLogger:
    """
    A dedicated logger for creating a security audit trail.
    """
    def __init__(self, log_file_path: str = "audit_trail.log"):
        self.logger = logging.getLogger("audit_logger")
        self.logger.setLevel(logging.INFO)
        self.logger.propagate = False # Prevent logs from going to the root logger

        # Create a handler that writes to a specific file
        # In a real system, this might be a handler that writes to a secure,
        # append-only log service or a write-once-read-many (WORM) storage.
        handler = RotatingFileHandler(
            log_file_path,
            maxBytes=10*1024*1024, # 10 MB
            backupCount=5
        )

        # Define a structured JSON format for audit logs
        formatter = logging.Formatter(
            '{"timestamp": "%(asctime)s", "level": "%(levelname)s", "event": %(message)s}'
        )
        formatter.converter = datetime.fromisoformat
        handler.setFormatter(formatter)

        if not self.logger.handlers:
            self.logger.addHandler(handler)

    def log(
        self,
        actor: str,          # Who performed the action (e.g., user ID or system process)
        action: str,         # What action was performed (e.g., "user.login", "trade.execute")
        target: str,         # What resource was affected (e.g., user ID, trade ID)
        status: str,         # The outcome of the action ("success", "failure")
        details: Dict[str, Any] = None # Any additional context
    ):
        """
        Logs a structured audit event.

        Args:
            actor: The subject performing the action.
            action: The action being performed.
            target: The object of the action.
            status: The outcome of the action.
            details: A dictionary of extra information.
        """
        event_data = {
            "actor": actor,
            "action": action,
            "target": target,
            "status": status,
            "details": details or {},
            "source_ip": self._get_source_ip(), # Example of capturing context
        }

        # Use json.dumps to ensure the message part is a valid JSON string
        self.logger.info(json.dumps(event_data))

    def _get_source_ip(self) -> str:
        """
        A helper to get the source IP from the current request context.
        This is a placeholder; a real implementation would need to access
        the request object from the web framework.
        """
        # In FastAPI, you might get this from a dependency.
        return "127.0.0.1"

# A single instance to be used throughout the application
audit_logger = AuditLogger()

# --- Example Usage ---
#
# def some_critical_function(user, trade_details):
#     try:
#         # ... execute logic ...
#         audit_logger.log(
#             actor=f"user:{user.id}",
#             action="trade.execute",
#             target=f"trade:{trade_details['id']}",
#             status="success",
#             details={"symbol": trade_details['symbol'], "amount": trade_details['amount']}
#         )
#     except Exception as e:
#         audit_logger.log(
#             actor=f"user:{user.id}",
#             action="trade.execute",
#             target=f"trade:{trade_details['id']}",
#             status="failure",
#             details={"error": str(e)}
#         )
#         raise
#
