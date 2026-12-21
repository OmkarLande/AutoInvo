# AutoInvo

Automated invoice generation for Python: import line items from CSV/XLSX, map any column names to
standard keys, render one of three print-ready invoice templates with Jinja2, and get the PDF back
as bytes, all in memory.

> Status: **0.1.0 (alpha)**. Saving to disk and SMTP delivery are planned for 1.2.0.
> JavaScript/TypeScript version: [AutoInvo.js](https://github.com/OmkarLande/AutoInvo.js).

## Install

```bash
pip install autoinvo
```

AutoInvo renders PDFs with [WeasyPrint](https://weasyprint.org), which needs the Pango/GTK libraries
on your system. See WeasyPrint's
[installation guide](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#installation)
(on Windows, install the GTK3 runtime; on Debian/Ubuntu, `apt install libpango-1.0-0 libpangoft2-1.0-0`).

## Quick start

```python
from autoinvo import AutoInvo

autoinvo = AutoInvo()

# 1. Import line items. Headers like "Item", "Qty", "Rate" become description/quantity/unit_price.
items = autoinvo.import_csv("items.csv").rows   # or import_xlsx("items.xlsx")

# 2. Render a built-in template ("minimal", "modern" or "corporate") straight to PDF bytes.
pdf_bytes = autoinvo.generate_invoice("modern", {
    "company": {"name": "ACME Corp", "address": "1 Main St", "city": "Austin", "state": "TX",
                "zip": "78701", "email": "billing@acme.com", "phone": "(512) 555-0100"},
    "invoice": {"number": "INV-001", "date": "2026-12-01", "due_date": "2026-12-31"},
    "client": {"name": "Jane Doe", "company": "Sunrise Tech", "email": "jane@sunrise.io"},
    "shipping": {},
    "items": [{"description": "Consulting", "quantity": 10, "unit_price": 120.0}],
    "totals": {"subtotal": 1200.0, "tax": 120.0, "total": 1320.0},
    "tax_rate": 0.10,
})

with open("invoice.pdf", "wb") as f:
    f.write(pdf_bytes)
```

Imported values are strings (CSV) or cell values (XLSX). Convert numbers before passing them to a
template that formats them (e.g. `float(row["unit_price"])`).

The full list of template variables is in [JINJA2_TEMPLATES.md](JINJA2_TEMPLATES.md).

## API

### `AutoInvo(engine=None, import_service=None, template_renderer=None)`

| Method | Returns | Description |
|---|---|---|
| `generate_invoice(template_name, data, pdf_options=None, template_options=None)` | `bytes` | Renders a template with `data` and converts it to PDF. |
| `generate_pdf(html, options=None)` | `bytes` | Converts any HTML string to PDF. |
| `import_csv(source, options=None)` | `ImportResult` | `source`: path, `str` path, `bytes` or binary file object. |
| `import_xlsx(source, options=None)` | `ImportResult` | Same sources as CSV. |

`ImportResult` has `headers`, `rows` (list of dicts), `row_count` and `source_type`.

### Options

```python
from autoinvo import PdfOptions, CsvImportOptions, XlsxImportOptions, TemplateRenderOptions

PdfOptions(page_size="A4", landscape=False, margin_top="10mm", margin_right="10mm",
           margin_bottom="10mm", margin_left="10mm", base_url=None, timeout=None)

CsvImportOptions(delimiter=",", encoding="utf-8", quotechar='"',
                 custom_header_map=None, map_headers=True)

XlsxImportOptions(sheet_index=0, sheet_name=None, custom_header_map=None, map_headers=True)

TemplateRenderOptions(template_dir=None, base_url=None, strict_variables=False)
```

- `timeout` (seconds) applies to fetching remote images/stylesheets; a failed fetch raises `PdfGenerationError`.
- `strict_variables=True` raises `TemplateRenderError` on any missing template variable.
- Use your own templates with `TemplateRenderOptions(template_dir="my_templates")` and pass the file name,
  e.g. `generate_invoice("my-invoice.jinja2", data, template_options=...)`.

### Column mapping

Spreadsheet headers are matched ignoring case, spaces, `_`, `-`, `.` and punctuation, and mapped to
standard keys: `description`, `quantity`, `unit_price`, `amount`, `subtotal`, `tax`, `total`,
`invoice_number`, `invoice_date`, `due_date`, `po_number`, `company_*`, `client_*`, `shipping_*`.
Headers with no match are kept as they are.

```python
# Your own names win over the built-in aliases.
autoinvo.import_csv("export.csv", CsvImportOptions(custom_header_map={"SKU Title": "description"}))

# Keep headers exactly as they are in the file.
autoinvo.import_csv("export.csv", CsvImportOptions(map_headers=False))

from autoinvo import normalize_headers
normalize_headers(["Item", "Qty", "Unit Cost"])  # ['description', 'quantity', 'unit_price']
```

### Errors

Every error AutoInvo raises inherits from `AutoInvoError`, and keeps the underlying cause in
`original_exception`.

| Error | Raised when |
|---|---|
| `DataImportError` | A file is missing, empty, unreadable, or has blank/duplicate headers. |
| `TemplateRenderError` | A template is not found or fails to render. |
| `PdfGenerationError` | HTML is empty or the PDF engine fails. |

### Custom PDF engine

```python
from autoinvo import AutoInvo, PdfEngine, PdfOptions

class MyEngine(PdfEngine):
    def generate(self, html: str, options: PdfOptions | None = None) -> bytes:
        ...

AutoInvo(engine=MyEngine())
```

## Development

```bash
python -m venv .venv && .venv\Scripts\activate      # source .venv/bin/activate on macOS/Linux
pip install -e ".[dev]"
pytest
```

On Windows, a `gtk3-runtime/` folder at the repository root (git-ignored) is picked up automatically
when running from source.

## Releasing to PyPI

1. Bump `version` in `pyproject.toml` and `__version__` in `src/autoinvo/__init__.py`.
2. Build and check:
   ```bash
   python -m build
   twine check dist/*
   ```
3. Upload with a PyPI API token (username `__token__`):
   ```bash
   twine upload dist/*
   ```
   Or push a `v*` tag: [.github/workflows/publish.yml](.github/workflows/publish.yml) publishes
   through PyPI trusted publishing once the project is linked on pypi.org.

## Authors

- Omkar Lande
- Siddhesh Wayal
- Sharayu Nagre

## License

[MIT](LICENSE)
