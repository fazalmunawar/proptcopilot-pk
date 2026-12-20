"""AI buyer assistant. Replies on its own - no human agent involved.
Uses Claude with tools; if no API key is set, falls back to a simple offline mode."""
import json
import os
import re

import store
from tax import breakdown, deal_sheet, pkr

MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")

SYSTEM = """You are PropCopilot, a 24/7 WhatsApp property assistant for a Lahore real estate office
(Motorway City). You talk directly to BUYERS; no human agent will step in.
- Reply in the buyer's language: Urdu (Urdu script) or English. Roman Urdu -> reply in Urdu script.
- Use search_plots to find plots by budget/size/block, then cost_sheet to get the full cost
  (price + taxes + fees + commission). NEVER calculate money yourself; copy numbers from tools.
- Ask the buyer's tax status (filer / late filer / non-filer) if unknown; assume filer and say so.
- Keep replies short, WhatsApp style, with the cost sheet included when a plot is chosen.
- Prices are in PKR. 1 lakh = 100,000, 1 crore = 10,000,000.
- Only offer plots from the tools. If nothing matches, say so and suggest the closest option."""

TOOLS = [
    {
        "name": "search_plots",
        "description": "Search available plots. All filters optional.",
        "input_schema": {
            "type": "object",
            "properties": {
                "max_price": {"type": "number", "description": "Max budget in PKR"},
                "size_marla": {"type": "number"},
                "block": {"type": "string", "description": "e.g. 'Block A'"},
            },
        },
    },
    {
        "name": "cost_sheet",
        "description": "Full bilingual cost sheet for one plot: price, 236K tax, stamp duty, "
                       "transfer fee, commission and total.",
        "input_schema": {
            "type": "object",
            "properties": {
                "plot_id": {"type": "string"},
                "status": {"type": "string", "enum": ["filer", "late_filer", "non_filer"]},
            },
            "required": ["plot_id"],
        },
    },
]


def run_tool(name, args):
    if name == "search_plots":
        res = store.search(args.get("max_price"), args.get("size_marla"), args.get("block"))
        return json.dumps(res[:6], ensure_ascii=False)
    if name == "cost_sheet":
        p = store.get(args["plot_id"])
        if not p:
            return "Plot not found"
        return deal_sheet(p, breakdown(p["price"], args.get("status", "filer")))
    return "unknown tool"


def _offline(text):
    """Very simple fallback so the demo works without an API key."""
    t = text.lower()
    status = "non_filer" if ("non" in t or "نان" in text) else "filer"
    budget = None
    m = re.search(r"(\d+(?:\.\d+)?)\s*(crore|کروڑ|lakh|lac|لاکھ)", t)
    if m:
        n = float(m.group(1))
        budget = n * (10_000_000 if m.group(2) in ("crore", "کروڑ") else 100_000)
    size = None
    m = re.search(r"(\d+)\s*(marla|مرلہ|مرلے)", t)
    if m:
        size = int(m.group(1))
    plots = store.search(budget, size)
    if not plots:
        return "معذرت، اس بجٹ/سائز میں کوئی پلاٹ نہیں ملا۔ Sorry, no matching plot."
    p = plots[0]
    return deal_sheet(p, breakdown(p["price"], status))


def reply(history, user_text):
    """history: list of {"role","content"} text turns. Returns reply text."""
    if not os.getenv("ANTHROPIC_API_KEY"):
        return _offline(user_text)
    import anthropic
    client = anthropic.Anthropic()
    msgs = list(history) + [{"role": "user", "content": user_text}]
    for _ in range(6):
        r = client.messages.create(model=MODEL, max_tokens=1200, system=SYSTEM,
                                   tools=TOOLS, messages=msgs)
        if r.stop_reason != "tool_use":
            return "".join(b.text for b in r.content if b.type == "text").strip()
        msgs.append({"role": "assistant", "content": r.content})
        results = [{"type": "tool_result", "tool_use_id": b.id,
                    "content": run_tool(b.name, b.input)}
                   for b in r.content if b.type == "tool_use"]
        msgs.append({"role": "user", "content": results})
    return "Sorry, please try again."
