#!/usr/bin/env python3
"""
CLI demo: extract a brief from a sample transcript and print it to the terminal.

Usage:
    python run_demo.py
"""

import io
import os
import sys

from dotenv import load_dotenv

load_dotenv()

# Windows terminals default to cp1252; force UTF-8 so emoji prints correctly.
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SAMPLE_TRANSCRIPT = """
Financial Advisor: Good afternoon, Michael. Thanks for taking the time to speak with me today.

Michael: Of course. I've been meaning to review my portfolio for a while now.

Advisor: Great. Can you tell me a bit about your current financial situation and what brings you in?

Michael: Sure. I'm 52, work as a senior engineer at a tech company. I've got about $400,000
in my 401k, maybe $80,000 in savings, and I own my home — still have about $150,000 left
on the mortgage. I'm hoping to retire around 62.

Advisor: That gives us about 10 years to work with. Are you currently contributing to your 401k?

Michael: Yes, maxing it out — $23,000 this year. My company also matches 6%.

Advisor: Excellent. What's your biggest concern right now, financially speaking?

Michael: Honestly, two things. First, I'm worried about sequence-of-returns risk — retiring
into a downturn could really hurt me. Second, my wife and I are thinking about helping our
son with a down payment on a house, maybe $50,000, but I'm not sure if we can afford it
without sacrificing our own retirement.

Advisor: Those are really important issues. Have you thought about how you'd like your money
invested going forward — more growth-oriented or shifting to more conservative?

Michael: I've been fairly aggressive up to now, but with 10 years to go, I think it's time
to start shifting more moderate. Maybe 60/40?

Advisor: That's a reasonable instinct. Have you looked at any specific products — annuities,
long-term care insurance, anything like that?

Michael: Not really. I've heard about annuities but I'm skeptical. I don't have any
long-term care coverage, and my wife doesn't either. That's probably something we should
address.

Advisor: For sure. One more question — is your wife involved in the financial decisions,
or is that primarily you?

Michael: We discuss big decisions together, but I'm the one who manages it day to day.
She'd need to be part of any major moves though.

Advisor: Understood. Let me put together a proposal for our next meeting. I think we have
a lot to work with here.

Michael: Sounds good. I'm also wondering about tax efficiency — I've heard Roth conversions
might make sense before retirement, but I haven't done anything about it.

Advisor: That's definitely worth exploring. Let's plan to cover that next time too.
"""


def print_brief(brief) -> None:
    CONF_ICON = {"high": "✅", "medium": "⚠️", "low": "❓"}
    LINE = "=" * 62

    print(f"\n{LINE}")
    print("  RETA PRE-CALL INTELLIGENCE BRIEF")
    print(LINE)

    print(f"\n📋  SUMMARY\n{brief.call_summary}")
    print(f"\n🎯  READINESS SCORE: {brief.readiness_score}/10")
    print(f"\n⚖️   RISK PROFILE: {brief.risk_profile.upper()}")
    print(f"\n💼  PRODUCT FIT\n{brief.product_fit}")

    print("\n📊  FINANCIAL PROFILE")
    for item in brief.financial_profile:
        icon = CONF_ICON.get(item.confidence, "")
        print(f"    {icon} {item.label}: {item.value}")

    print("\n⚠️   KEY CONCERNS")
    for c in brief.key_concerns:
        print(f"    • {c}")

    print("\n❓  SUGGESTED QUESTIONS")
    for q in brief.suggested_questions:
        print(f"    • {q}")

    print("\n🔍  UNKNOWNS")
    for u in brief.unknowns:
        print(f"    • {u}")

    print("\n✅  NEXT STEPS")
    for s in brief.next_steps:
        print(f"    • {s}")

    print(f"\n{LINE}\n")


def main() -> None:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print(
            "Error: ANTHROPIC_API_KEY environment variable is not set.\n"
            "Copy .env.example to .env, fill in your key, then run:\n"
            "    set ANTHROPIC_API_KEY=<your-key>   (Windows)\n"
            "    export ANTHROPIC_API_KEY=<your-key>  (Mac/Linux)",
            file=sys.stderr,
        )
        sys.exit(1)

    from reta.extractor import extract_brief

    print("Extracting brief from sample transcript…")
    brief = extract_brief(SAMPLE_TRANSCRIPT)

    # brief is a Pydantic model; convert to plain dict for display helpers
    data = brief.model_dump()

    class _BriefProxy:
        def __init__(self, d):
            self.__dict__.update(d)
            self.financial_profile = [
                type("Item", (), item)() for item in d["financial_profile"]
            ]

    print_brief(_BriefProxy(data))


if __name__ == "__main__":
    main()
