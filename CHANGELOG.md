# Changelog

## 0.1.1

- README: link to the npm package, PyPI version badge, and links that also work on PyPI. No code changes.

## 0.1.0

First release.

- `AutoInvo` facade: `import_csv`, `import_xlsx`, `generate_invoice`, `generate_pdf`.
- CSV and XLSX importers that return flat rows (`ImportResult`).
- Column mapping: common header names are normalized to standard keys (`custom_header_map`, `map_headers`).
- Three built-in Jinja2 invoice templates: `minimal`, `modern`, `corporate`.
- In-memory HTML-to-PDF rendering with WeasyPrint, with page size, margins and asset timeouts.
- Errors: `AutoInvoError` base, `DataImportError`, `TemplateRenderError`, `PdfGenerationError`.
