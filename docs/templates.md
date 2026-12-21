# Invoice templates

AutoInvo ships three print-ready Jinja2 templates. Pick one by name:

```python
pdf = AutoInvo().generate_invoice("minimal", data)   # or "modern", "corporate"
```

| Name | File | Look |
|---|---|---|
| `minimal` | `minimal-invoice.jinja2` | Plain black and white, compact. |
| `modern` | `modern-invoice.jinja2` | Colored header, status badge, banking details. |
| `corporate` | `corporate-invoice.jinja2` | Formal layout with terms, warranty and tax IDs. |

Templates and their CSS live in [`src/autoinvo/templates/invoices/`](../src/autoinvo/templates/invoices).
The `.html` files next to them are static previews you can open in a browser.

## Data

Pass a dict with the sections below. Missing text fields render as empty. Fields marked **number**
are formatted with two decimals, so they must be `int` or `float` (convert imported CSV strings first).

```python
data = {
    "company":  {...},
    "invoice":  {...},
    "client":   {...},
    "shipping": {...},
    "items":    [{"description": "Consulting", "quantity": 10, "unit_price": 120.0}],
    "totals":   {"subtotal": 1200.0, "tax": 120.0, "total": 1320.0},
    "tax_rate": 0.10,
}
```

### `company`

| Field | Used by |
|---|---|
| `name`, `email`, `phone` | all |
| `address`, `city`, `state`, `zip` | minimal, modern |
| `website`, `year` | modern |
| `headquarters`, `fax`, `tax_id` | corporate |

### `invoice`

| Field | Used by |
|---|---|
| `number`, `date`, `due_date`, `po_number` | all |
| `notes` | minimal, modern |
| `footer_text` | minimal |
| `status` (shown upper-case), `payment_method`, `payment_terms`, `banking_details` (optional) | modern |
| `payment_method`, `payment_terms`, `client_reference`, `service_terms`, `warranty`, `footer_notes`, `late_payment_policy` (optional) | corporate |

### `client` (bill to)

| Field | Used by |
|---|---|
| `company`, `address`, `city`, `state`, `zip`, `email` | all |
| `name` | minimal, modern |
| `contact_person`, `title`, `country`, `tax_id` | corporate |

### `shipping` (ship to)

| Field | Used by |
|---|---|
| `company`, `address`, `city`, `state`, `zip` | all |
| `name` | minimal, modern |
| `department`, `country` | corporate |

### `items`

A list of line items. Each item has `description`, `quantity` (**number**) and `unit_price`
(**number**). The line amount is calculated as `quantity * unit_price`.

### `totals` and `tax_rate`

| Field | Notes |
|---|---|
| `totals.subtotal`, `totals.tax`, `totals.total` | **number** |
| `totals.shipping` | **number**, corporate only, row hidden when empty or 0 |
| `tax_rate` | **number**, e.g. `0.1` is shown as "10.0%" |

AutoInvo does not calculate totals for you; pass the values you want printed.

## From imported data

Imported column names are mapped to `description`, `quantity` and `unit_price`, so imported rows can
become line items after converting the numbers:

```python
rows = autoinvo.import_csv("items.csv").rows
items = [
    {"description": r["description"], "quantity": float(r["quantity"]), "unit_price": float(r["unit_price"])}
    for r in rows
]
```

## Your own templates

Any Jinja2 template works. Put it in a folder and point `template_dir` at it:

```python
from autoinvo import AutoInvo, TemplateRenderOptions

pdf = AutoInvo().generate_invoice(
    "my-invoice.jinja2",
    data,
    template_options=TemplateRenderOptions(template_dir="my_templates", strict_variables=True),
)
```

Relative links such as `<link rel="stylesheet" href="styles/my.css">` resolve against `template_dir`.
`strict_variables=True` raises `TemplateRenderError` when the template uses a variable you did not pass.
Values are HTML-escaped (autoescape is on).
