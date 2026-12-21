"""Tests for AutoInvo.generate_invoice (template rendering + PDF)."""

import pytest

from autoinvo import AutoInvo, PdfEngine, PdfOptions, TemplateRenderError

DATA = {
    "company": {"name": "ACME Corp"},
    "invoice": {"number": "INV-1"},
    "client": {"name": "Jane"},
    "shipping": {},
    "items": [{"description": "Widget", "quantity": 2, "unit_price": 10.0}],
    "totals": {"subtotal": 20.0, "tax": 2.0, "total": 22.0},
    "tax_rate": 0.1,
}


class CapturingEngine(PdfEngine):
    def generate(self, html: str, options: PdfOptions | None = None) -> bytes:
        self.html, self.options = html, options
        return b"%PDF-1.7 fake"


@pytest.mark.parametrize("name", ["minimal", "modern", "corporate"])
def test_builtin_templates_render_and_resolve_css(name):
    engine = CapturingEngine()
    AutoInvo(engine=engine).generate_invoice(name, DATA)
    assert "ACME Corp" in engine.html and "Widget" in engine.html
    assert engine.options.base_url.startswith("file://")
    assert engine.options.base_url.endswith("/invoices/")


def test_explicit_base_url_is_kept():
    engine = CapturingEngine()
    AutoInvo(engine=engine).generate_invoice("minimal", DATA, PdfOptions(base_url="https://cdn.example/"))
    assert engine.options.base_url == "https://cdn.example/"


def test_unknown_template_raises_template_render_error():
    with pytest.raises(TemplateRenderError, match="nope"):
        AutoInvo(engine=CapturingEngine()).generate_invoice("nope", DATA)


def test_generate_invoice_real_pdf():
    pdf = AutoInvo().generate_invoice("modern", DATA)
    assert pdf.startswith(b"%PDF")
