"""Synthetic plant catalog for ShopFloor FixDesk.

All data is synthetic (explicitly allowed by the Infer-a-thon rules:
"we're judging the agent first"). It models a small Indian manufacturing
plant: machines, a past-fix knowledge base, spare-part stock, and service
contracts. In production these tables would come from the plant's CMMS/ERP.
"""

MACHINES = [
    {
        "id": "CNC-3",
        "name": "CNC Milling Machine 3",
        "model": "VMC-850",
        "description": "CNC vertical machining centre for metal parts",
        "aliases": ["cnc", "milling", "vmc", "metal cutting", "spindle wali machine"],
        "contract": {"type": "AMC", "vendor": "ShreeTools Services", "active_until": "2027-03-31"},
    },
    {
        "id": "INJ-1",
        "name": "Injection Moulding Machine 1",
        "model": "IM-450",
        "description": "Injection moulding machine that makes plastic parts",
        "aliases": ["injection", "moulding", "plastic", "plastic part", "plastic ke part",
                    "badi machine", "molding"],
        "contract": {"type": "AMC", "vendor": "PolyServe India", "active_until": "2026-09-30"},
    },
    {
        "id": "GEN-2",
        "name": "Diesel Generator 2",
        "model": "DG-500kVA",
        "description": "Diesel generator set for plant power backup",
        "aliases": ["generator", "gen set", "genset", "dg", "diesel generator"],
        "contract": {"type": "IN_HOUSE", "vendor": None, "active_until": None},
    },
    {
        "id": "AIR-1",
        "name": "Air Compressor 1",
        "model": "AC-75",
        "description": "Screw air compressor for pneumatic lines",
        "aliases": ["compressor", "air compressor", "hawa wali machine"],
        "contract": {"type": "AMC", "vendor": "AirServe", "active_until": "2027-06-30"},
    },
]

# Past fixes: the plant's repair history the agent matches against.
# symptoms = canonical symptom tags (see extract.SYMPTOM_LEXICON).
PAST_FIXES = [
    {
        "id": "F-101",
        "machine_id": "CNC-3",
        "title": "Spindle overheating with alarm E-402",
        "error_codes": ["E-402"],
        "symptoms": ["overheating", "spindle", "alarm"],
        "text": "Spindle temperature rises during long runs, thermal alarm E-402, "
                "coolant flow weak. Root cause: clogged coolant pump filter.",
        "root_cause": "Clogged coolant pump filter starving spindle cooling",
        "steps": [
            "Stop the machine and let the spindle cool below 40 C",
            "Open the coolant pump cover and remove the filter (SP-CPF-01)",
            "Fit the new filter and top up coolant to the mark",
            "Run the spindle at 2000 rpm for 5 minutes and confirm no alarm",
        ],
        "parts": [{"part_id": "SP-CPF-01", "qty": 1}],
        "vendor_only": False,
        "downtime_min": 35,
    },
    {
        "id": "F-102",
        "machine_id": "CNC-3",
        "title": "Axis servo alarm E-210 during rapid traverse",
        "error_codes": ["E-210"],
        "symptoms": ["servo", "alarm", "axis_stall"],
        "text": "X axis stops during rapid traverse, servo overload alarm E-210. "
                "Root cause: chips packed in the axis way cover.",
        "root_cause": "Chip build-up in axis way cover causing servo overload",
        "steps": [
            "Power off and lock out the machine",
            "Remove the X axis way cover and clear packed chips",
            "Check the servo coupling for damage, refit the cover",
            "Jog the axis end to end and confirm no alarm",
        ],
        "parts": [],
        "vendor_only": False,
        "downtime_min": 50,
    },
    {
        "id": "F-103",
        "machine_id": "INJ-1",
        "title": "Nozzle leakage with moulding pressure drop",
        "error_codes": [],
        "symptoms": ["leakage", "pressure_drop", "nozzle"],
        "text": "Plastic leaks and drools from the nozzle, injection pressure does "
                "not build up, parts come out short. Root cause: worn nozzle tip "
                "and a weak heater band.",
        "root_cause": "Worn nozzle tip letting melt escape so pressure cannot build",
        "steps": [
            "Purge the barrel and bring the nozzle to working temperature",
            "Remove the worn nozzle tip (SP-NOZ-450) with the hot wrench",
            "Fit the new nozzle tip and check the heater band reading",
            "Run 5 test shots and confirm full parts with no drooling",
        ],
        "parts": [{"part_id": "SP-NOZ-450", "qty": 1}],
        "vendor_only": False,
        "downtime_min": 45,
    },
    {
        "id": "F-104",
        "machine_id": "GEN-2",
        "title": "Generator cranks but fails to start",
        "error_codes": [],
        "symptoms": ["start_failure", "battery_weak", "cranking"],
        "text": "DG set cranks slowly and does not fire in the morning. Battery "
                "voltage low under load. Root cause: battery at end of life.",
        "root_cause": "Starter battery at end of life, voltage collapses under cranking load",
        "steps": [
            "Measure battery voltage under cranking load (below 9.6 V = replace)",
            "Disconnect and remove the old battery (SP-BAT-150)",
            "Fit the new battery, clean and grease the terminals",
            "Start the set and run on load for 10 minutes",
        ],
        "parts": [{"part_id": "SP-BAT-150", "qty": 1}],
        "vendor_only": False,
        "downtime_min": 60,
    },
    {
        "id": "F-105",
        "machine_id": "AIR-1",
        "title": "Compressor pressure low on the line",
        "error_codes": [],
        "symptoms": ["pressure_drop", "air_leak"],
        "text": "Line pressure falls below 6 bar under load, hissing near the dryer. "
                "Root cause: cracked dryer drain valve leaking air.",
        "root_cause": "Cracked dryer drain valve leaking compressed air",
        "steps": [
            "Isolate the dryer and vent the receiver",
            "Replace the drain valve (SP-DRV-75)",
            "Restart and confirm line pressure holds at 7 bar under load",
        ],
        "parts": [{"part_id": "SP-DRV-75", "qty": 1}],
        "vendor_only": False,
        "downtime_min": 40,
    },
    {
        "id": "F-107",
        "machine_id": "CNC-3",
        "title": "Tool changer jam with alarm E-118",
        "error_codes": ["E-118"],
        "symptoms": ["jam", "tool_changer", "alarm"],
        "text": "Tool stuck half-way in the changer arm, alarm E-118, spindle holds "
                "the tool. Root cause: tool taper dirty and arm sensor misaligned.",
        "root_cause": "Dirty tool taper and misaligned changer arm sensor",
        "steps": [
            "Lock out the machine before reaching into the changer",
            "Use the manual tool-release to free the stuck tool",
            "Clean the tool taper and spindle taper with a lint-free cloth",
            "Re-align the arm sensor and run 3 empty tool changes",
        ],
        "parts": [],
        "vendor_only": False,
        "downtime_min": 30,
    },
]

PARTS = {
    "SP-CPF-01": {"name": "Coolant pump filter", "stock": 4, "unit_cost_inr": 850},
    "SP-NOZ-450": {"name": "Nozzle tip IM-450", "stock": 2, "unit_cost_inr": 3400},
    "SP-BAT-150": {"name": "Starter battery 12V 150Ah", "stock": 1, "unit_cost_inr": 14500},
    "SP-DRV-75": {"name": "Dryer drain valve", "stock": 3, "unit_cost_inr": 1250},
}

# A floor technician may approve in-house work up to this amount.
# Anything above it is a money commitment and must wait for a supervisor.
TECHNICIAN_AUTHORITY_LIMIT_INR = 10000

MACHINE_BY_ID = {m["id"]: m for m in MACHINES}
FIX_BY_ID = {f["id"]: f for f in PAST_FIXES}
