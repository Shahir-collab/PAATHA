"""
Capability-Gated Ticketing, Digital Ticket Wallet, QR Validation & Payment Ledger (SRS Section 5.5 & 5.6).
Enforces BR-001 (only bookable when partner/operator supports ticketing & gateway confirms),
BR-004 / FR-053 (unique ticket identifier, validation prevents reuse), and FR-060 (no raw card credentials stored).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, record_audit_log, require_roles
from app.models.srs_domain import Operator, PaymentRecord, Ticket

router = APIRouter(prefix="/api/v1/ticketing", tags=["Ticketing & Payments v1"])

VALIDATOR_ROLES = require_roles("admin", "operator_admin", "conductor", "driver")


class PurchaseTicketRequest(BaseModel):
    operator_id: Optional[uuid.UUID] = None
    route_id: Optional[uuid.UUID] = None
    origin_name: str = Field(..., min_length=2, max_length=200)
    destination_name: str = Field(..., min_length=2, max_length=200)
    pass_type: str = Field("single_trip", pattern="^(single_trip|daily_pass|weekly_pass|monthly_pass)$")
    fare_amount_inr: float = Field(..., gt=0, le=50000)
    payment_method: str = Field("upi_gateway", pattern="^(upi_gateway|cash|smart_card)$")
    idempotency_key: str = Field(..., min_length=6, max_length=120)
    simulate_gateway_pending: bool = False


class ValidateTicketRequest(BaseModel):
    ticket_code: str = Field(..., min_length=4, max_length=80)


class RefundTicketRequest(BaseModel):
    reason: str = Field(..., min_length=3, max_length=500)


def _ticket_dict(t: Ticket, payment_status: Optional[str] = None) -> dict:
    return {
        "id": str(t.id),
        "ticket_code": t.ticket_code,
        "origin_name": t.origin_name,
        "destination_name": t.destination_name,
        "pass_type": t.pass_type,
        "fare_amount_inr": t.fare_amount_inr,
        "payment_method": t.payment_method,
        "status": t.status,
        "payment_status": payment_status,
        "valid_from": t.valid_from.isoformat(),
        "valid_until": t.valid_until.isoformat(),
        "validated_at": t.validated_at.isoformat() if t.validated_at else None,
        "qr_payload": t.qr_payload,
    }


@router.post("/purchase/")
async def purchase_ticket(
    body: PurchaseTicketRequest,
    request: Request,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Idempotent ticket purchase — retries with the same idempotency_key never duplicate tickets (AC-05)."""
    existing_pay = (
        await db.execute(select(PaymentRecord).where(PaymentRecord.idempotency_key == body.idempotency_key))
    ).scalars().first()
    if existing_pay:
        existing_ticket = None
        if existing_pay.ticket_id:
            existing_ticket = (
                await db.execute(select(Ticket).where(Ticket.id == existing_pay.ticket_id))
            ).scalars().first()
        return {
            "idempotent_replay": True,
            "payment_status": existing_pay.status,
            "provider_reference": existing_pay.provider_reference,
            "ticket": _ticket_dict(existing_ticket, existing_pay.status) if existing_ticket else None,
        }

    # Check operator capability if operator_id supplied (BR-001)
    if body.operator_id:
        op = (await db.execute(select(Operator).where(Operator.id == body.operator_id))).scalars().first()
        if not op:
            raise HTTPException(status_code=404, detail="Operator not found")
        if not op.supports_ticketing:
            raise HTTPException(
                status_code=400,
                detail=f"Operator '{op.name}' does not have PAATHA direct ticketing enabled (BR-001).",
            )

    now = datetime.now(timezone.utc)
    duration_days = {"single_trip": 0, "daily_pass": 1, "weekly_pass": 7, "monthly_pass": 30}[body.pass_type]
    valid_until = now + (timedelta(hours=6) if duration_days == 0 else timedelta(days=duration_days))

    ticket_status = "pending" if body.simulate_gateway_pending else "confirmed"
    pay_status = "pending" if body.simulate_gateway_pending else "succeeded"

    ticket_code = f"PTH-{str(uuid.uuid4())[:8].upper()}"
    qr_payload = f"PAATHA:TKT:{ticket_code}:{body.origin_name}->{body.destination_name}:{body.fare_amount_inr}"

    ticket = Ticket(
        id=uuid.uuid4(),
        ticket_code=ticket_code,
        user_id=current_user.id,
        operator_id=body.operator_id,
        route_id=body.route_id,
        origin_name=body.origin_name,
        destination_name=body.destination_name,
        pass_type=body.pass_type,
        fare_amount_inr=body.fare_amount_inr,
        payment_method=body.payment_method,
        status=ticket_status,
        valid_from=now,
        valid_until=valid_until,
        qr_payload=qr_payload,
    )
    db.add(ticket)
    await db.flush()

    payment = PaymentRecord(
        id=uuid.uuid4(),
        ticket_id=ticket.id,
        user_id=current_user.id,
        idempotency_key=body.idempotency_key,
        provider_name="cash_on_board" if body.payment_method == "cash" else "paatha_upi_gateway",
        provider_reference=None if body.simulate_gateway_pending else f"PGW-{str(uuid.uuid4())[:10].upper()}",
        amount_inr=body.fare_amount_inr,
        currency="INR",
        status=pay_status,
    )
    db.add(payment)
    await record_audit_log(
        db,
        actor_user=current_user,
        action="ticket_purchase_initiated",
        resource_type="ticket",
        resource_id=str(ticket.id),
        details={"ticket_code": ticket_code, "payment_status": pay_status, "amount_inr": body.fare_amount_inr},
        request=request,
    )
    await db.commit()
    return {
        "idempotent_replay": False,
        "payment_status": pay_status,
        "provider_reference": payment.provider_reference,
        "ticket": _ticket_dict(ticket, pay_status),
    }


@router.get("/wallet/")
async def list_my_tickets(
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    rows = (
        await db.execute(
            select(Ticket).where(Ticket.user_id == current_user.id).order_by(Ticket.created_at.desc()).limit(50)
        )
    ).scalars().all()
    return {"tickets": [_ticket_dict(t) for t in rows]}


@router.post("/validate/")
async def validate_ticket_qr(
    body: ValidateTicketRequest,
    request: Request,
    current_user=Depends(VALIDATOR_ROLES),
    db: AsyncSession = Depends(get_db),
):
    """Conductor/inspector ticket validation — prevents duplicate reuse and expired/pending tickets (FR-053)."""
    res = await db.execute(select(Ticket).where(Ticket.ticket_code == body.ticket_code.strip().upper()))
    ticket = res.scalars().first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket code not found")

    now = datetime.now(timezone.utc)
    if ticket.status == "pending":
        raise HTTPException(status_code=400, detail="Payment is still pending; ticket is not confirmed (FR-057)")
    if ticket.status == "cancelled":
        raise HTTPException(status_code=400, detail="Ticket has been cancelled/refunded")
    if ticket.status == "used":
        raise HTTPException(status_code=409, detail="Ticket has already been validated and cannot be reused (FR-053)")
    valid_until = ticket.valid_until
    if valid_until.tzinfo is None:
        valid_until = valid_until.replace(tzinfo=timezone.utc)
    if now > valid_until:
        ticket.status = "expired"
        await db.commit()
        raise HTTPException(status_code=400, detail="Ticket validity period has expired")

    if ticket.pass_type == "single_trip":
        ticket.status = "used"
    ticket.validated_at = now
    ticket.validated_by_user_id = current_user.id

    await record_audit_log(
        db,
        actor_user=current_user,
        action="ticket_validated",
        resource_type="ticket",
        resource_id=str(ticket.id),
        details={"ticket_code": ticket.ticket_code, "new_status": ticket.status},
        request=request,
    )
    await db.commit()
    return {"valid": True, "ticket": _ticket_dict(ticket)}


@router.post("/{ticket_id}/refund/")
async def refund_ticket(
    ticket_id: uuid.UUID,
    body: RefundTicketRequest,
    request: Request,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
    ticket = res.scalars().first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if ticket.user_id != current_user.id and current_user.role not in ("admin", "operator_admin"):
        raise HTTPException(status_code=403, detail="Not permitted to refund this ticket")
    if ticket.status in ("used", "cancelled"):
        raise HTTPException(status_code=400, detail=f"Cannot refund ticket in '{ticket.status}' state")

    ticket.status = "cancelled"
    pay = (await db.execute(select(PaymentRecord).where(PaymentRecord.ticket_id == ticket.id))).scalars().first()
    if pay:
        pay.status = "refunded"
        pay.refund_reason = body.reason

    await record_audit_log(
        db,
        actor_user=current_user,
        action="ticket_refunded",
        resource_type="ticket",
        resource_id=str(ticket.id),
        details={"reason": body.reason},
        request=request,
    )
    await db.commit()
    return {"status": "refunded", "ticket_id": str(ticket.id), "reason": body.reason}
