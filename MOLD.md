# Product Mold: Larkspur Pantry (prod-f1cc38b0)
- **Version:** `1.0.0`
- **Run ID:** `01a28f25-2cd8-75e5-9f51-308d6103eccf`
- **Source Conversation Log:** `C:\Users\Robel\Downloads\Tenx\week2\delivery-harness\conversations\larkspur-order-1.jsonl`

## Goal
Handle customer requests for skipping, pausing, canceling, changing addresses, swapping meals, and complaints about missing or spoiled items end to end, ensuring kitchen and accounts accuracy and same-day resolution.

## Escalation Rules (Human Handoff)
- **E1**: Refund or store credit requests without photo evidence for spoiled items (Source: `persona:aoife` — Require human review before moving money.)
- **E2**: Requests received after packing cutoff times for delivery week (Source: `persona:declan` — Changes after cutoff apply to next week; escalate if unclear or urgent.)
- **E3** `[DEFAULT]`: Unknown customer or missing order records in ticket (Source: `persona:aoife` — No explicit source for handling unknown customers; default to escalation for safety.)

## Rules
- **R1 — Allergen Compliance**: If a meal contains any allergen listed in the customer's account -> Do not pack or deliver that meal
  - Numbers: `{}` | Source: `policy:allergens`
  - Reason: Explicit allergen packing prohibition stated in policy page 'Allergens'.
- **R2 — Cutoff Times for Skips, Pauses, Changes, and Swaps**: If a customer requests skip, pause, change, or swap for a delivery -> Apply changes only if request is before packing cutoff time for that delivery week; otherwise apply to following week
  - Numbers: `{"Tuesday_box_cutoff_hour": 18, "Tuesday_box_cutoff_day": "Sunday", "Thursday_box_cutoff_hour": 18, "Thursday_box_cutoff_day": "Tuesday", "Saturday_box_cutoff_hour": 18, "Saturday_box_cutoff_day": "Thursday"}` | Source: `persona:declan`
  - Reason: Updated cutoff times override outdated 48-hour rule from policy 'Changing your box'.
- **R3 — Refund for Missing Items**: If customer reports missing items within 7 days of delivery -> Refund the meal price amount to customer's card
  - Numbers: `{"notification_days_limit": 7}` | Source: `policy:changes, persona:aoife`
  - Reason: Policy states 7-day contact window; refund equals meal price per Aoife's reply.
- **R4 — Store Credit for Spoiled Items**: If customer reports spoiled items and provides photo evidence -> Issue store credit equal to meal price; if no photo, request photo and do not move money
  - Numbers: `{}` | Source: `persona:aoife`
  - Reason: Refund only with photo; otherwise request photo and no money movement.
- **R5 — Same-Day Resolution Goal**: For all customer requests -> Resolve or escalate within the same calendar day
  - Numbers: `{}` | Source: `persona:roisin`
  - Reason: Explicit client goal for customer satisfaction.
- **R6 — Escalate Refunds and Store Credit Increases**: If refund or store credit volume increases beyond normal monthly levels -> Escalate to human agent without automated payment or account changes
  - Numbers: `{}` | Source: `persona:aoife`
  - Reason: Aoife states these situations must always be handled by humans.

## Approval Gates
- Channel `teamchat`, threshold `0` cents (`>=`) — Source: `persona:aoife`

## Handled Event Kinds
- `ticket.created`: Process customer requests for skip, pause, cancel, address change, meal swap, or complaints per rules (Source: `request_text`)
- `approval.decided`: Apply approved refunds or credits; reject or escalate otherwise (Source: `persona:aoife`)
- `timer.daily_09_00`: Check for late packing list changes and escalate if needed (Source: `persona:declan`)
- `system.error`: Retry on temporary errors; escalate on persistent missing records or duplicates (Source: `persona:aoife`)
