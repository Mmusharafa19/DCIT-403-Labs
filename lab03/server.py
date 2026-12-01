"""Lab 3, Steps 2 and 4: an MCP server in front of the pharmacy stock CSV.

    cd lab03 && python server.py                                  # stdio server (used by clients)
    cd lab03 && npx @modelcontextprotocol/inspector python server.py   # test in the Inspector

Read tools (percepts):  check_stock, search_items, list_expiring, price_quote
Write tool (actuator):  record_sale  (validated: never sells stock that does not exist)
Stretch:                resource stock://summary, prompt restock_report

Never print() in this file: over stdio, stdout carries the MCP protocol messages.
"""
import csv
import os
import tempfile
from datetime import date, timedelta
from pathlib import Path

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("pharmacy-stock")
DATA = Path(__file__).resolve().parent / "data" / "pharmacy_stock.csv"  # works from any folder
FIELDS = ["item", "strength", "form", "quantity", "unit_price_ghs", "expiry_date"]


def load() -> list[dict]:
    with open(DATA, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save(rows: list[dict]) -> None:
    """Write to a temp file, then replace, so a crash never leaves a half-written CSV."""
    fd, tmp = tempfile.mkstemp(dir=DATA.parent, suffix=".csv")
    with os.fdopen(fd, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, DATA)


def _match(rows, item, strength=""):
    rows = [r for r in rows if item.lower().strip() in r["item"].lower()]
    if strength:
        s = strength.lower().replace(" ", "")
        rows = [r for r in rows if s in r["strength"].lower().replace(" ", "")]
    return rows


# ---------------------------------------------------------------- read tools (percepts)

@mcp.tool()
def check_stock(item: str, strength: str = "") -> list[dict]:
    """Look up the stock of one medicine. Returns matching rows with item, strength, form,
    quantity (number of packs in stock), unit_price_ghs (price per pack) and expiry_date.
    item: medicine name or part of it, e.g. "amoxicillin". strength: optional, e.g. "500mg".
    An empty list means the pharmacy does not stock that item. quantity "0" means out of stock."""
    return _match(load(), item, strength)


@mcp.tool()
def search_items(query: str) -> list[dict]:
    """Search the catalogue by any word in the item name, strength or form, e.g. "syrup",
    "inhaler", "tablets" or "vitamin". Use this when the user does not give an exact medicine
    name. Returns the same fields as check_stock."""
    q = query.lower().strip()
    return [r for r in load()
            if q in f'{r["item"]} {r["strength"]} {r["form"]}'.lower()]


@mcp.tool()
def list_expiring(days: int = 60) -> list[dict]:
    """List items whose expiry_date is within the next `days` days (default 60), soonest first.
    Already-expired items are included and marked. Each row gains days_left (negative if expired)."""
    today = date.today()
    out = []
    for r in load():
        left = (date.fromisoformat(r["expiry_date"]) - today).days
        if left <= days:
            out.append({**r, "days_left": left, "expired": left < 0})
    return sorted(out, key=lambda r: r["days_left"])


@mcp.tool()
def price_quote(item: str, strength: str, qty: int) -> dict:
    """Work out what `qty` packs of one item cost (unit_price_ghs x qty), and whether there is
    enough stock. Does NOT sell anything: use record_sale for an actual sale.
    strength is required because prices differ by strength, e.g. Paracetamol "500mg" vs "120mg/5ml"."""
    rows = _match(load(), item, strength)
    if len(rows) != 1:
        return {"ok": False, "error": _ambiguity(item, strength, rows)}
    r = rows[0]
    unit = float(r["unit_price_ghs"])
    return {"ok": True, "item": r["item"], "strength": r["strength"], "form": r["form"],
            "qty": qty, "unit_price_ghs": unit, "total_ghs": round(unit * qty, 2),
            "in_stock": int(r["quantity"]), "enough_stock": int(r["quantity"]) >= qty}


# ---------------------------------------------------------------- write tool (actuator)

@mcp.tool()
def record_sale(item: str, strength: str, qty: int) -> dict:
    """Record a sale and REDUCE the stock in the database. Only call this when the user clearly
    says a sale has been made (e.g. "sell 3 packs", "record a sale"); never for price questions.
    item and strength must identify exactly one product, e.g. item="Amoxicillin", strength="500mg".
    qty is the number of packs sold and must be a positive whole number.
    The sale is REFUSED (stock unchanged) if qty is not positive, the product is not found or is
    ambiguous, the product has expired, or there are not enough packs in stock.
    Returns ok=true with the new quantity, or ok=false with the reason to tell the user."""
    try:
        qty = int(qty)
    except (TypeError, ValueError):
        return {"ok": False, "error": f"Sale refused: quantity '{qty}' is not a whole number."}
    if qty <= 0:
        return {"ok": False, "error": f"Sale refused: quantity must be positive (got {qty})."}

    rows = load()
    matches = _match(rows, item, strength)
    if len(matches) != 1:
        return {"ok": False, "error": "Sale refused: " + _ambiguity(item, strength, matches)}
    r = matches[0]
    label = f'{r["item"]} {r["strength"]} {r["form"]}'
    if date.fromisoformat(r["expiry_date"]) < date.today():
        return {"ok": False, "error": f"Sale refused: {label} expired on {r['expiry_date']}."}
    have = int(r["quantity"])
    if qty > have:
        return {"ok": False, "error": f"Sale refused: only {have} pack(s) of {label} in stock, "
                                      f"cannot sell {qty}. Stock unchanged."}

    r["quantity"] = str(have - qty)  # r is a reference into rows
    save(rows)
    total = round(float(r["unit_price_ghs"]) * qty, 2)
    return {"ok": True, "message": f"Sold {qty} x {label} for GHS {total:.2f}.",
            "quantity_before": have, "quantity_after": have - qty, "total_ghs": total}


def _ambiguity(item, strength, rows):
    if not rows:
        return f"no product matches item='{item}' strength='{strength}'."
    options = "; ".join(f'{r["item"]} {r["strength"]} ({r["form"]})' for r in rows)
    return f"item='{item}' strength='{strength}' matches {len(rows)} products: {options}. " \
           "Ask the user which one and give the exact strength."


# ---------------------------------------------------------------- stretch: resource and prompt

@mcp.resource("stock://summary")
def stock_summary() -> str:
    """A read-only snapshot of the whole stock: counts, out-of-stock and soon-expiring items."""
    rows = load()
    soon = date.today() + timedelta(days=60)
    out = [f'{r["item"]} {r["strength"]}' for r in rows if int(r["quantity"]) == 0]
    exp = [f'{r["item"]} {r["strength"]} ({r["expiry_date"]})' for r in rows
           if date.fromisoformat(r["expiry_date"]) <= soon]
    value = sum(int(r["quantity"]) * float(r["unit_price_ghs"]) for r in rows)
    return (f"Products: {len(rows)}\nTotal stock value: GHS {value:,.2f}\n"
            f"Out of stock: {', '.join(out) or 'none'}\n"
            f"Expiring within 60 days: {', '.join(exp) or 'none'}")


@mcp.prompt()
def restock_report(days: int = 60) -> str:
    """A reusable prompt template asking the agent for a restock and expiry report."""
    return (f"Using the pharmacy tools, list items that are out of stock or below 15 packs, and "
            f"items expiring within {days} days. For each, recommend reorder, discount or return "
            "to supplier, in a short table.")


if __name__ == "__main__":
    mcp.run()
