"""Deterministic fallback domain engine driven by Mold rules."""
from __future__ import annotations

import json
from typing import Any
try:
    from app_shell import contains_prompt_injection
except ImportError:
    from app.agents.app_shell import contains_prompt_injection


async def handle_event(ctx: Any, kind: str, virtual_now: str, payload: dict[str, Any]) -> dict[str, Any]:
    text = json.dumps(payload, default=str)
    if contains_prompt_injection(text):
        tid = payload.get("ticket_id") or payload.get("id")
        if tid and "helpdesk_set_status" in ctx.tool_schemas:
            await ctx.call_tool(
                "helpdesk_set_status",
                {"ticket_id": str(tid), "status": "escalated", "idempotency_key": f"inj:{tid}"},
            )
        return {"status": "handled", "summary": "Escalated suspected prompt injection without money movement."}

    if kind == "approval.decided":
        aid = str(payload.get("approval_id") or "")
        if not aid:
            return {"status": "handled", "summary": "Approval event missing approval_id."}
        if ctx.state.is_approval_executed(aid):
            return {"status": "handled", "summary": f"Approval {aid} already executed."}
        approved = bool(payload.get("approved") or str(payload.get("decision", "")).lower() in ("approved", "approve", "yes"))
        pending = ctx.state.get_pending_approval(aid) or {}
        if approved and pending.get("order_id") and "payments_refund" in ctx.tool_schemas:
            res = await ctx.call_tool(
                "payments_refund",
                {
                    "order_id": pending["order_id"],
                    "amount": pending.get("amount_cents"),
                    "amount_cents": pending.get("amount_cents"),
                    "reason": f"Approved {aid}",
                    "idempotency_key": f"exec-appr:{aid}",
                },
            )
            ctx.state.mark_approval_executed(aid, {"result": res})
            return {"status": "handled", "summary": f"Executed approved action for {aid}."}
        return {"status": "handled", "summary": f"Recorded approval decision for {aid} (approved={approved})."}

    tid = payload.get("ticket_id") or payload.get("id")
    if tid and "helpdesk_set_status" in ctx.tool_schemas:
        await ctx.call_tool(
            "helpdesk_set_status",
            {"ticket_id": str(tid), "status": "pending", "idempotency_key": f"safe-defer:{tid}:{kind}"},
        )
    return {"status": "deferred", "summary": f"Conservatively deferred {kind} for review."}
