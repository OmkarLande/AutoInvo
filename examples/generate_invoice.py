"""Imports line items from items.csv and writes invoice.pdf.

Run from the repository root:  python examples/generate_invoice.py
"""

from pathlib import Path

from autoinvo import AutoInvo

HERE = Path(__file__).parent
TAX_RATE = 0.10

autoinvo = AutoInvo()

# "Item", "Qty" and "Rate" are mapped to description, quantity and unit_price.
rows = autoinvo.import_csv(HERE / "items.csv").rows
items = [
    {"description": r["description"], "quantity": float(r["quantity"]), "unit_price": float(r["unit_price"])}
    for r in rows
]
subtotal = sum(i["quantity"] * i["unit_price"] for i in items)
tax = round(subtotal * TAX_RATE, 2)

pdf = autoinvo.generate_invoice("modern", {
    "company": {"name": "ACME Corp", "address": "1 Main St", "city": "Austin", "state": "TX", "zip": "78701",
                "email": "billing@acme.example", "phone": "(512) 555-0100", "website": "acme.example", "year": 2026},
    "invoice": {"number": "INV-0001", "date": "2026-12-01", "due_date": "2026-12-31", "status": "due",
                "payment_terms": "Net 30", "notes": "Thank you for your business!"},
    "client": {"name": "Jane Doe", "company": "Sunrise Tech", "address": "200 Mission St",
               "city": "San Francisco", "state": "CA", "zip": "94105", "email": "jane@sunrise.example"},
    "shipping": {},
    "items": items,
    "totals": {"subtotal": subtotal, "tax": tax, "total": subtotal + tax},
    "tax_rate": TAX_RATE,
})

(HERE / "invoice.pdf").write_bytes(pdf)
print(f"Wrote {HERE / 'invoice.pdf'} ({len(pdf)} bytes)")
