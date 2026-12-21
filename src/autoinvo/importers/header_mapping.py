"""Column mapping: normalizes custom spreadsheet headers into fixed internal keys.

Keys match the variables used by the built-in invoice templates (snake_case).
Matching ignores case, spacing, underscores, dashes, dots and punctuation,
so "Unit Price", "unit_price" and "UNIT-PRICE" all map to ``unit_price``.
"""

import re

HeaderMapping = dict[str, str]

STANDARD_HEADER_ALIASES: dict[str, list[str]] = {
    "description": ["item", "product", "service", "line item", "line description",
                    "item description", "product description", "service description"],
    "quantity": ["qty", "qnty", "count", "amount ordered"],
    "unit_price": ["unit price", "unit cost", "price", "rate", "unitprice", "cost"],
    "amount": ["line total", "line amount", "extended amount"],
    "subtotal": ["sub total", "sub-total"],
    "tax": ["tax amount", "vat", "sales tax"],
    "total": ["total due", "amount due", "invoice total", "grand total", "total amount"],
    "invoice_number": ["invoice number", "invoice #", "inv number", "invoice id", "invoice no"],
    "invoice_date": ["invoice date", "bill date", "issue date"],
    "due_date": ["due date", "payment due date"],
    "po_number": ["po number", "purchase order number", "purchase order", "po#", "po"],
    "company_name": ["company name", "vendor name", "seller name"],
    "company_address": ["company address", "vendor address", "seller address", "business address"],
    "company_email": ["company email", "vendor email", "seller email"],
    "company_phone": ["company phone", "vendor phone", "seller phone", "company phone number"],
    "client_name": ["bill to", "bill to name", "billed to", "customer", "customer name",
                    "client", "client name"],
    "client_company": ["bill to company", "customer company", "client company"],
    "client_address": ["bill to address", "billing address", "customer address", "client address"],
    "client_email": ["bill to email", "customer email", "client email", "billing email"],
    "shipping_name": ["ship to", "ship to name", "shipping name", "ship to contact"],
    "shipping_company": ["ship to company", "shipping company"],
    "shipping_address": ["ship to address", "shipping address", "delivery address"],
}


def _key(value: str) -> str:
    value = re.sub(r"[_\-.\s]+", " ", value.strip().lower())
    return re.sub(r"[^a-z0-9 ]+", "", value).strip()


_DEFAULT_LOOKUP: dict[str, str] = {}
for _canonical, _aliases in STANDARD_HEADER_ALIASES.items():
    for _alias in [_canonical, *_aliases]:
        _DEFAULT_LOOKUP[_key(_alias)] = _canonical


def normalize_headers(
    headers: list[str],
    custom_header_map: HeaderMapping | None = None,
    use_default_aliases: bool = True,
) -> list[str]:
    """Maps raw headers to standard keys.

    ``custom_header_map`` entries win over the built-in aliases. Headers with no
    match are kept as-is.

    Raises:
        ValueError: If two headers end up with the same key.
    """
    custom = {_key(k): v.strip() for k, v in (custom_header_map or {}).items() if _key(k)}
    result: list[str] = []
    seen: set[str] = set()
    for header in headers:
        k = _key(header)
        mapped = custom.get(k) or (_DEFAULT_LOOKUP.get(k) if use_default_aliases else None) or header
        if mapped.lower() in seen:
            raise ValueError(f"Duplicate header after mapping: {mapped}")
        seen.add(mapped.lower())
        result.append(mapped)
    return result
