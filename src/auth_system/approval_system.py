"""
Approval Workflow System.

This module provides a generic framework for creating and managing multi-step
approval workflows. This is useful for actions that require oversight,
such as large trades, strategy changes, or user access requests.
"""
from enum import Enum
from typing import Dict, Any, Optional, List
from datetime import datetime
from pydantic import BaseModel, Field

from src.app_core.logger import logger
# from src.database.models import ApprovalRequest, User

class ApprovalStatus(str, Enum):
    """The status of an approval request."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"

class ApprovalRequest(BaseModel):
    """Represents a single request that requires approval."""
    id: int
    requester_id: int
    approver_id: Optional[int] = None
    status: ApprovalStatus = ApprovalStatus.PENDING
    request_type: str  # e.g., "high_risk_trade", "strategy_update"
    payload: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    comments: List[str] = Field(default_factory=list)

class ApprovalSystem:
    """
    Manages the lifecycle of approval requests.
    """
    # In-memory store for demonstration. In a real app, this would be a DB table.
    _requests: Dict[int, ApprovalRequest] = {}
    _next_id: int = 1

    @classmethod
    async def create_request(
        cls,
        requester_id: int,
        request_type: str,
        payload: Dict[str, Any],
        approver_id: Optional[int] = None
    ) -> ApprovalRequest:
        """
        Creates a new approval request.

        Args:
            requester_id: The ID of the user making the request.
            request_type: A string identifying the type of request.
            payload: The data associated with the request.
            approver_id: The ID of the user who needs to approve it.

        Returns:
            The created ApprovalRequest object.
        """
        req_id = cls._next_id
        new_request = ApprovalRequest(
            id=req_id,
            requester_id=requester_id,
            request_type=request_type,
            payload=payload,
            approver_id=approver_id
        )
        cls._requests[req_id] = new_request
        cls._next_id += 1

        logger.info(f"Created new approval request #{req_id} of type '{request_type}' for user {requester_id}.")
        # In a real app, you would also trigger a notification to the approver.
        return new_request

    @classmethod
    async def get_request(cls, request_id: int) -> Optional[ApprovalRequest]:
        """Retrieves an approval request by its ID."""
        return cls._requests.get(request_id)

    @classmethod
    async def process_decision(
        cls,
        request_id: int,
        approver_id: int,
        decision: ApprovalStatus,
        comment: Optional[str] = None
    ) -> Optional[ApprovalRequest]:
        """
        Processes a decision (approve/reject) for a request.

        Args:
            request_id: The ID of the request to process.
            approver_id: The ID of the user making the decision.
            decision: The decision (must be APPROVED or REJECTED).
            comment: An optional comment from the approver.

        Returns:
            The updated request, or None if not found or invalid.
        """
        request = await cls.get_request(request_id)
        if not request:
            logger.error(f"Approval decision failed: Request #{request_id} not found.")
            return None

        if request.status != ApprovalStatus.PENDING:
            logger.warning(f"Attempted to process already-completed request #{request_id}.")
            return None

        # Optional: Check if the approver_id is the designated approver
        if request.approver_id and request.approver_id != approver_id:
            logger.error(f"User {approver_id} is not authorized to approve request #{request_id}.")
            return None

        if decision not in [ApprovalStatus.APPROVED, ApprovalStatus.REJECTED]:
            logger.error(f"Invalid decision '{decision.value}' for request #{request_id}.")
            return None

        request.status = decision
        request.approver_id = approver_id
        request.updated_at = datetime.utcnow()
        if comment:
            request.comments.append(f"[{decision.value.upper()}] by user {approver_id}: {comment}")

        logger.info(f"Request #{request_id} has been {decision.value} by user {approver_id}.")

        # In a real app, trigger the post-approval action here.
        # For example, if it was a trade, now execute the trade.
        # if decision == ApprovalStatus.APPROVED:
        #     trade_payload = request.payload
        #     await trading_service.execute_trade(**trade_payload)

        return request
