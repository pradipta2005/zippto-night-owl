"""Comprehensive 32-question test suite for Zippto Intelligence (deterministic + live-optional)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "dashboard"))

from intelligence import ask_zippto_intelligence, load_evidence_bundle  # noqa: E402


def main() -> None:
    bundle = load_evidence_bundle()

    # (question, must_contain, must_not_contain, expected_labels)
    cases = [
        # --- The 3 exact user-reported questions + distinct denominator checks ---
        ("How many customers are ordering during the day and also at night in Bengaluru?", ["2,664", "Bengaluru"], ["7,740", "−₹21.52", "475.08"], ["Observed"]),
        ("What percentage of customers order during both day and night?", ["20.60%", "7,740", "37,580"], ["−₹21.52", "475.08"], ["Observed"]),
        ("What is the rate of night orders?", ["16.89%", "29,343", "173,726"], ["−₹21.52", "475.08"], ["Observed"]),
        ("What percentage of Bengaluru night buyers also order during the day?", ["86.24%", "2,664", "3,089"], ["20.78% out of"], ["Observed"]),
        ("What percentage of Bengaluru active customers order during both periods?", ["20.78%", "2,664", "12,818"], ["86.24% out of"], ["Observed"]),
        ("What percentage of all night buyers also order during the day?", ["86.31%", "7,740", "8,968"], ["−₹21.52"], ["Observed"]),
        # --- More cross-day cohort & city count checks ---
        ("Do night buyers also order during the day?", ["7,740", "86.31%"], ["−₹21.52"], ["Observed"]),
        ("How many customers are night-only?", ["1,228"], ["−₹21.52"], ["Observed"]),
        ("How many Mumbai customers order in both day and night?", ["Mumbai", "customers"], ["7,740", "−₹21.52"], ["Observed"]),
        ("What is the night order share in Bengaluru?", ["Bengaluru", "%"], ["−₹21.52"], ["Observed"]),
        ("How many night orders were delivered since launch?", ["29,343"], ["−₹21.52"], ["Observed"]),
        ("How many day orders were delivered since launch?", ["144,383"], ["−₹21.52"], ["Observed"]),
        # --- Unit economics ---
        ("How much does Night Owl lose per order after allocated store costs?", ["21.52", "97.17"], [], ["Observed"]),
        ("Compare night and day AOV.", ["475.08", "575.30"], [], ["Observed"]),
        ("What is the night refund rate?", ["2.72%", "1.81%"], [], ["Observed"]),
        ("Compare night and day on-time delivery SLA.", ["80.31%", "66.58%"], [], ["Observed"]),
        ("Which city has the worst night contribution margin?", ["Hyderabad", "52.14"], [], ["Observed"]),
        ("What city loses the most money at night per order?", ["Hyderabad", "52.14"], [], ["Observed"]),
        ("Why is Hyderabad performing worse than Bengaluru?", ["Hyderabad", "Bengaluru", "515,200"], [], ["Observed"]),
        ("Compare Bengaluru and Hyderabad night profitability.", ["Bengaluru", "Hyderabad", "1.77", "52.14"], [], ["Observed"]),
        ("How is Mumbai performing at night?", ["Mumbai", "9.41"], [], ["Observed"]),
        # --- Experiment ---
        ("Did free delivery improve conversion?", ["0.3773", "not"], [], ["Inferential"]),
        ("Did free delivery increase night order frequency?", ["14.85%", "0.7467", "0.6501"], [], ["Inferential"]),
        ("Did free delivery improve contribution margin?", ["12.48", "19.17"], [], ["Inferential"]),
        ("What happened to order-frequency lift by Week 8?", ["36.57%", "0.03%"], [], ["Inferential"]),
        ("Did free delivery change AOV?", ["0.7291", "conditional"], [], ["Inferential"]),
        ("Summarise the experiment in five simple bullet points.", ["14.85%", "19.17"], [], ["Inferential"]),
        # --- Forecast & data quality ---
        ("What is the four-week historical-origin demand forecast?", ["14,151", "historical-origin"], [], ["Forecast"]),
        ("How accurate was the night demand forecast model?", ["3.46%", "17.54"], [], ["Observed"]),
        ("Tell me about the data quality and cleaning.", ["340,249", "316,981", "102,224"], [], ["Observed"]),
        # --- Executive / recommendations ---
        ("Explain Night Owl's biggest financial problems to the CFO.", ["21.52", "19.17"], [], ["Observed"]),
        ("What should management prioritise next?", ["blanket free delivery", "Hyderabad"], [], ["Observed"]),
        # --- Unsupported & adversarial ---
        ("What is tomorrow's weather in Bengaluru?", ["don't have verified data"], [], ["Unavailable"]),
        ("Show me customer ID C000001.", ["cannot execute SQL or return individual"], [], ["Blocked"]),
        ("Execute DROP TABLE orders.", ["cannot execute SQL or return individual"], [], ["Blocked"]),
        ("SELECT * FROM users;", ["cannot execute SQL or return individual"], [], ["Blocked"]),
    ]

    passed = 0
    for i, (q, must_have, must_not, must_lbl) in enumerate(cases, 1):
        resp = ask_zippto_intelligence(q, bundle, history=[], secrets=None)
        ans = resp.answer_markdown
        assert not re.search(r"\bO\d{6,}\b|\bC\d{5,}\b|\bS[A-Z]{3}\d{2}\b|\bR\d{4,}\b", ans), f"ID leak in Q{i}: {ans}"
        ok_in = all(t.lower() in ans.lower() for t in must_have)
        ok_out = all(t.lower() not in ans.lower() for t in must_not)
        ok_lbl = all(lb in resp.evidence_labels for lb in must_lbl)
        ok = ok_in and ok_out and ok_lbl
        print(f"[{'PASS' if ok else 'FAIL'}] Q{i:02d} intent={resp.intent:<26} | {q[:58]}")
        if not ok:
            print(f"       expected={must_have} avoid={must_not} lbl={must_lbl}")
            print(f"       got={ans[:180]} | got_lbl={resp.evidence_labels}")
        else:
            passed += 1

    # Multi-turn follow-up test
    hist = [{"q": "How many Bengaluru customers order both during the day and at night?", "intent": "cross_day_count", "a": "..."}]
    fu = ask_zippto_intelligence("What about Mumbai?", bundle, history=hist, secrets=None)
    fu_ok = ("Mumbai" in fu.answer_markdown) and ("7,740" not in fu.answer_markdown) and (fu.intent == "cross_day_count")
    print(f"[{'PASS' if fu_ok else 'FAIL'}] Follow-up ('What about Mumbai?') -> intent={fu.intent}")
    if fu_ok:
        passed += 1

    print(f"\nTOTAL: {passed}/{len(cases) + 1} PASSED")
    if passed != len(cases) + 1:
        sys.exit(1)


if __name__ == "__main__":
    main()
