"""Rule engine: decide APPROVE / ASK / HOLD from plant rules + history.

Every decision carries its reasons. Money commitments (part cost above the
technician authority limit, or any purchase of an out-of-stock part) are
never approved by the agent — they are HELD for a human supervisor.
"""

from .catalog import MACHINE_BY_ID, PARTS, TECHNICIAN_AUTHORITY_LIMIT_INR


def decide(extraction, match_result):
    if match_result["abstained"] or not extraction["machine_id"]:
        missing = []
        if not extraction["machine_id"]:
            missing.append("which machine")
        if not extraction["error_codes"] and len(extraction["symptoms"]) < 2:
            missing.append("the alarm code on the screen, or what the machine was doing when it stopped")
        return {
            "status": "ASK",
            "reasons": ["Not enough information to match a known fix safely — asking instead of guessing."],
            "missing": missing,
            "estimated_cost_inr": 0,
            "pending_human_approval": False,
            "fix_id": None,
        }

    fix_id = match_result["best"]["fix_id"]
    from .catalog import FIX_BY_ID

    fix = FIX_BY_ID[fix_id]
    machine = MACHINE_BY_ID[fix["machine_id"]]
    reasons = [f"Matched past fix {fix['id']} ({fix['title']}) with confidence "
               f"{match_result['best']['confidence']:.2f}."]

    cost = 0
    for part in fix["parts"]:
        info = PARTS[part["part_id"]]
        cost += info["unit_cost_inr"] * part["qty"]
        if info["stock"] < part["qty"]:
            return {
                "status": "HOLD",
                "reasons": reasons + [f"Part {part['part_id']} ({info['name']}) is out of stock "
                                      f"— ordering it is a purchase, so a supervisor must approve."],
                "missing": [],
                "estimated_cost_inr": cost,
                "pending_human_approval": True,
                "fix_id": fix_id,
            }

    contract = machine["contract"]
    if fix["vendor_only"] and contract["type"] == "AMC":
        return {
            "status": "HOLD",
            "reasons": reasons + [f"{machine['id']} is under an AMC with {contract['vendor']} and this "
                                  f"repair is vendor-only — routed to the vendor, not done in-house."],
            "missing": [],
            "estimated_cost_inr": cost,
            "pending_human_approval": True,
            "fix_id": fix_id,
        }

    if cost > TECHNICIAN_AUTHORITY_LIMIT_INR:
        return {
            "status": "HOLD",
            "reasons": reasons + [f"Estimated part cost Rs {cost:,} exceeds the technician authority "
                                  f"limit of Rs {TECHNICIAN_AUTHORITY_LIMIT_INR:,} — held for "
                                  f"supervisor approval before any money is committed."],
            "missing": [],
            "estimated_cost_inr": cost,
            "pending_human_approval": True,
            "fix_id": fix_id,
        }

    if fix["parts"]:
        part_desc = ", ".join(
            f"{PARTS[p['part_id']]['name']} x{p['qty']} (stock {PARTS[p['part_id']]['stock']})"
            for p in fix["parts"]
        )
        reasons.append(f"Parts in stock: {part_desc}. Estimated cost Rs {cost:,}, "
                       f"within the technician authority limit.")
    else:
        reasons.append("No parts needed; procedure only, no cost.")
    reasons.append("Approved for in-house repair by the reporting technician.")
    return {
        "status": "APPROVE",
        "reasons": reasons,
        "missing": [],
        "estimated_cost_inr": cost,
        "pending_human_approval": False,
        "fix_id": fix_id,
    }
