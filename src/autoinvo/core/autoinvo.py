"""Facade module for autoinvo package."""

from dataclasses import replace

from autoinvo.importers.contracts import ImportSource
from autoinvo.importers.models import CsvImportOptions, ImportResult, XlsxImportOptions
from autoinvo.importers.service import ImportService
from autoinvo.pdf.contracts import PdfEngine
from autoinvo.pdf.generator import PdfGenerator
from autoinvo.pdf.models import PdfOptions
from autoinvo.pdf.weasyprint_engine import WeasyPrintEngine
from autoinvo.templates.contracts import TemplateData, TemplateRenderOptions, TemplateRenderer
from autoinvo.templates.service import JinjaTemplateRenderer

class AutoInvo:
    """Main entry point: import data, render invoice templates and generate PDFs."""

    def __init__(
        self,
        engine: PdfEngine | None = None,
        import_service: ImportService | None = None,
        template_renderer: TemplateRenderer | None = None,
    ) -> None:
        """Creates the facade. Every dependency is optional and defaults to the built-in one:
        WeasyPrint for PDFs, CSV/XLSX importers, and the Jinja2 renderer for templates.
        """
        self._pdf_generator = PdfGenerator(engine or WeasyPrintEngine())
        self._import_service = import_service or ImportService()
        self._template_renderer: TemplateRenderer = template_renderer or JinjaTemplateRenderer()

    def generate_pdf(self, html: str, options: PdfOptions | None = None) -> bytes:
        """Converts an HTML string to PDF bytes. Raises PdfGenerationError on failure."""
        return self._pdf_generator.generate(html, options)

    def import_csv(self, source: ImportSource, options: CsvImportOptions | None = None) -> ImportResult:
        """Reads a CSV path, bytes or binary file into rows. Raises DataImportError on failure."""
        return self._import_service.import_csv(source, options)

    def import_xlsx(self, source: ImportSource, options: XlsxImportOptions | None = None) -> ImportResult:
        """Reads an XLSX path, bytes or binary file into rows. Raises DataImportError on failure."""
        return self._import_service.import_xlsx(source, options)

    def generate_invoice(
        self,
        template_name: str,
        data: TemplateData,
        pdf_options: PdfOptions | None = None,
        template_options: TemplateRenderOptions | None = None,
    ) -> bytes:
        """Render an invoice template and generate a PDF.

        Args:
            template_name: "minimal", "modern", "corporate", or a template file name
                inside ``template_options.template_dir``.
            data: Template variables (company, invoice, client, shipping, items, totals, ...).
            pdf_options: Optional PDF layout options.
            template_options: Optional template directory / strict-variable settings.

        Raises:
            TemplateRenderError: If the template is missing or fails to render.
            PdfGenerationError: If PDF generation fails.
        """
        html = self._template_renderer.render(
            template_name=template_name,
            data=data,
            options=template_options,
        )
        opts = pdf_options or PdfOptions()
        if opts.base_url is None:
            # Resolve the template's relative stylesheet links (e.g. styles/minimal.css).
            base = template_options.base_url if template_options else None
            if base is None and isinstance(self._template_renderer, JinjaTemplateRenderer):
                base = self._template_renderer.template_dir(template_options).as_uri() + "/"
            opts = replace(opts, base_url=base)
        return self.generate_pdf(html, opts)