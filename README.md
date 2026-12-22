# AutoInvo

[![PyPI](https://img.shields.io/pypi/v/autoinvo)](https://pypi.org/project/autoinvo/)

Invoice generation for Python. Import line items from CSV or Excel, map any column names to standard
keys, fill one of three print-ready invoice templates, and get the PDF back as bytes. Everything runs
in memory.

> **Status: 0.1.2 (alpha).** Saving to disk and email delivery are planned for 1.2.0.
> Using Node.js? Install [`autoinvo` from npm](https://www.npmjs.com/package/autoinvo) ([source](https://github.com/OmkarLande/AutoInvo.js)).

- [Install](#install)
- [Quick start](#quick-start)
- [Importing data](#importing-data)
- [Column mapping](#column-mapping)
- [Templates](#templates)
- [PDF options](#pdf-options)
- [Errors](#errors)
- [Extending](#extending)
- [Security](#security)
- [Development](#development)

## Install

```bash
pip install autoinvo
```

Python 3.10 or newer. PDFs are rendered by [WeasyPrint](https://weasyprint.org), which needs the
Pango libraries on your system:

- **Debian/Ubuntu:** `sudo apt install libpango-1.0-0 libpangoft2-1.0-0`
- **macOS:** `brew install pango`
- **Windows:** install the [GTK3 runtime](https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases)

See WeasyPrint's [installation guide](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#installation)
if the import fails.

## Quick start

```python
from autoinvo import AutoInvo

autoinvo = AutoInvo()

pdf = autoinvo.generate_invoice("modern", {
    "company":  {"name": "ACME Corp", "email": "billing@acme.example", "phone": "(512) 555-0100"},
    "invoice":  {"number": "INV-0001", "date": "2026-12-01", "due_date": "2026-12-31"},
    "client":   {"name": "Jane Doe", "company": "Sunrise Tech", "email": "jane@sunrise.example"},
    "shipping": {},
    "items":    [{"description": "Consulting", "quantity": 10, "unit_price": 120.0}],
    "totals":   {"subtotal": 1200.0, "tax": 120.0, "total": 1320.0},
    "tax_rate": 0.10,
})

with open("invoice.pdf", "wb") as f:
    f.write(pdf)
```

A complete script that reads items from a CSV is in [examples/generate_invoice.py](https://github.com/OmkarLande/AutoInvo/blob/main/examples/generate_invoice.py).

## Importing data

```python
result = autoinvo.import_csv("items.csv")     # path, str path, bytes or a binary file object
result = autoinvo.import_xlsx("items.xlsx")   # same sources

result.headers    # ['description', 'quantity', 'unit_price']
result.rows       # [{'description': 'Web design', 'quantity': '1', 'unit_price': '1500'}, ...]
result.row_count  # 3
```

- Header cells and string values are trimmed, and blank rows are skipped.
- Missing cells become `""`. CSV values are always strings; XLSX keeps numbers, dates and booleans.
- Empty files, blank headers and duplicate headers raise `DataImportError`.

```python
from autoinvo import CsvImportOptions, XlsxImportOptions

autoinvo.import_csv("items.csv", CsvImportOptions(delimiter=";", encoding="latin-1"))
autoinvo.import_xlsx("book.xlsx", XlsxImportOptions(sheet_name="Items"))   # or sheet_index=1
```

| `CsvImportOptions` | Default | |
|---|---|---|
| `delimiter` | `","` | |
| `encoding` | `"utf-8"` | A UTF-8 BOM is handled automatically. |
| `quotechar` | `'"'` | |
| `custom_header_map` | `None` | See [column mapping](#column-mapping). |
| `map_headers` | `True` | |

| `XlsxImportOptions` | Default | |
|---|---|---|
| `sheet_index` | `0` | |
| `sheet_name` | `None` | Wins over `sheet_index`. |
| `custom_header_map` | `None` | |
| `map_headers` | `True` | |

## Column mapping

Spreadsheets name their columns in many ways. On import, AutoInvo maps common names to fixed keys,
ignoring case, spaces, `_`, `-`, `.` and punctuation:

| Key | Matches (examples) |
|---|---|
| `description` | Item, Product, Service, Line Item |
| `quantity` | Qty, Count |
| `unit_price` | Price, Rate, Unit Cost |
| `amount` | Line Total, Line Amount |
| `subtotal`, `tax`, `total` | Sub-total, VAT, Grand Total, Amount Due |
| `invoice_number`, `invoice_date`, `due_date`, `po_number` | Invoice #, Issue Date, PO |
| `company_*`, `client_*`, `shipping_*` | Vendor Name, Bill To, Customer Email, Ship To Address |

The full list is in [`header_mapping.py`](src/autoinvo/importers/header_mapping.py). Headers that match
nothing are kept as they are.

```python
# Your own names win over the built-in ones.
autoinvo.import_csv("export.csv", CsvImportOptions(custom_header_map={"SKU Title": "description"}))

# Keep the file's headers untouched.
autoinvo.import_csv("export.csv", CsvImportOptions(map_headers=False))

# Use the mapper on its own.
from autoinvo import normalize_headers
normalize_headers(["Item", "Qty", "Unit Cost"])   # ['description', 'quantity', 'unit_price']
```

If two columns map to the same key (for example "Qty" and "Quantity"), the import raises `DataImportError`.

## Templates

| Name | Look |
|---|---|
| `minimal` | Plain black and white, compact. |
| `modern` | Colored header, status badge, banking details. |
| `corporate` | Formal layout with terms, warranty and tax IDs. |

Every field each template reads is listed in [docs/templates.md](https://github.com/OmkarLande/AutoInvo/blob/main/docs/templates.md). Amount fields must
be numbers (they are printed with two decimals), and AutoInvo does not calculate totals for you.

To use your own Jinja2 template:

```python
from autoinvo import TemplateRenderOptions

autoinvo.generate_invoice(
    "my-invoice.jinja2",
    data,
    template_options=TemplateRenderOptions(template_dir="my_templates", strict_variables=True),
)
```

To render any HTML without a template, use `autoinvo.generate_pdf(html)`.

## PDF options

```python
from autoinvo import PdfOptions

autoinvo.generate_invoice("minimal", data, PdfOptions(page_size="Letter", margin_top="20mm"))
```

| `PdfOptions` | Default | |
|---|---|---|
| `page_size` | `"A4"` | Any CSS page size: `A4`, `Letter`, `A5`, `210mm 297mm`, ... |
| `landscape` | `False` | |
| `margin_top`, `margin_right`, `margin_bottom`, `margin_left` | `"10mm"` | CSS lengths. |
| `base_url` | `None` | Where relative images and stylesheets are loaded from. Set automatically for built-in templates. |
| `timeout` | `None` | Seconds per remote asset. When set, a slow or missing asset raises `PdfGenerationError` instead of being skipped. |

## Errors

Every error AutoInvo raises is an `AutoInvoError`, and keeps the underlying exception in
`original_exception`.

```python
from autoinvo import AutoInvoError

try:
    pdf = autoinvo.generate_invoice("modern", data)
except AutoInvoError as e:
    print(e, e.original_exception)
```

| Error | Raised when |
|---|---|
| `DataImportError` | The file is missing, empty or unreadable, or has blank or duplicate headers. |
| `TemplateRenderError` | The template does not exist, has a syntax error, or misses a variable in strict mode. |
| `PdfGenerationError` | The HTML is empty, the PDF engine fails, or an asset fails while `timeout` is set. |

## Extending

Each part can be replaced:

```python
from autoinvo import AutoInvo, PdfEngine, PdfOptions, TemplateRenderer

class MyEngine(PdfEngine):
    def generate(self, html: str, options: PdfOptions | None = None) -> bytes:
        ...  # return PDF bytes

class MyRenderer(TemplateRenderer):
    def render(self, template_name, data, options=None) -> str:
        ...  # return HTML

AutoInvo(engine=MyEngine(), template_renderer=MyRenderer())
```

Custom CSV/XLSX readers implement `DataImporter`:

```python
from autoinvo.importers import ImportService

AutoInvo(import_service=ImportService(csv_importer=MyCsvReader()))
```

## Security

- Template values are HTML-escaped, so customer data cannot inject markup into an invoice.
- `generate_pdf(html)` renders the HTML you give it, including `<img>` and `<link>` URLs, which
  WeasyPrint fetches (also `file://` paths). Do not pass HTML from untrusted users without sanitizing it.
- XLSX files that define XML entities (used to exhaust memory) are rejected.
- Imported files are only read, never executed. XLSX formulas are not evaluated; their last saved
  values are used.

To report a vulnerability, contact the maintainers privately instead of opening a public issue.

## Development

```bash
git clone https://github.com/OmkarLande/AutoInvo.git
cd AutoInvo
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

On Windows, if WeasyPrint cannot find GTK, point it at the runtime folder:
`set WEASYPRINT_DLL_DIRECTORIES=C:\path\to\gtk3-runtime`.

Project layout:

```
src/autoinvo/
  core/        AutoInvo facade
  importers/   CSV/XLSX readers and column mapping
  templates/   Jinja2 renderer and the built-in invoice templates
  pdf/         PDF engine (WeasyPrint) and options
tests/         pytest suite
examples/      runnable example
docs/          template reference
```

### Releasing

Releases are published by the [veronica.yml](https://github.com/OmkarLande/AutoInvo/blob/main/veronica.yml) pipeline on Veronica. Every push runs the
tests; the Publish stage uploads to PyPI only when the version is not on PyPI yet.

1. Update `version` in `pyproject.toml`, `__version__` in `src/autoinvo/__init__.py` and
   [CHANGELOG.md](https://github.com/OmkarLande/AutoInvo/blob/main/CHANGELOG.md).
2. Merge to `main`. Veronica tests and publishes the new version.
3. Tag it: `git tag v0.1.2 && git push origin v0.1.2`.

One-time setup: create a PyPI API token (scoped to this project after the first release) and add it to
the Veronica project's environment as `PYPI_TOKEN`. Never commit it.

To publish by hand instead: `python -m build`, `twine check dist/*`, then `twine upload dist/*`
(username `__token__`, password: the token).

## Authors

- Omkar Lande
- Siddhesh Wayal
- Sharayu Nagre

## License

[MIT](https://github.com/OmkarLande/AutoInvo/blob/main/LICENSE)
