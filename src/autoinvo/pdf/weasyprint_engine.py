"""PDF engine backed by WeasyPrint."""

from weasyprint import CSS, HTML
from weasyprint.urls import FatalURLFetchingError, URLFetcher

from autoinvo.pdf.contracts import PdfEngine
from autoinvo.pdf.exceptions import PdfGenerationError
from autoinvo.pdf.models import PdfOptions


class WeasyPrintEngine(PdfEngine):
    """Converts HTML to PDF bytes in memory with WeasyPrint."""

    def generate(self, html: str, options: PdfOptions | None = None) -> bytes:
        """Converts an HTML string into PDF bytes.

        Raises:
            PdfGenerationError: If rendering fails, or an asset fails to load when
                ``options.timeout`` is set.
        """
        opts = options or PdfOptions()
        size = f"{opts.page_size} landscape" if opts.landscape else opts.page_size
        page_css = CSS(string=(
            f"@page {{ size: {size}; margin: {opts.margin_top} {opts.margin_right} "
            f"{opts.margin_bottom} {opts.margin_left}; }}"
        ))
        # With a timeout set, a slow or failing asset aborts the render instead of being skipped.
        url_fetcher = URLFetcher(timeout=opts.timeout, fail_on_errors=True) if opts.timeout is not None else None

        try:
            pdf_bytes = HTML(string=html, base_url=opts.base_url, url_fetcher=url_fetcher).write_pdf(
                stylesheets=[page_css]
            )
        except (Exception, FatalURLFetchingError) as e:  # FatalURLFetchingError is a BaseException
            raise PdfGenerationError(f"WeasyPrint engine failed to generate PDF: {e}", original_exception=e) from e
        if not pdf_bytes:
            raise PdfGenerationError("WeasyPrint returned an empty PDF.")
        return pdf_bytes
