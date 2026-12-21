"""autoinvo: automated invoice generation (templates, CSV/XLSX import, PDF)."""

from autoinvo.exceptions import AutoInvoError
from autoinvo.core.autoinvo import AutoInvo
from autoinvo.importers.contracts import DataImporter
from autoinvo.importers.exceptions import DataImportError, ImportError  # ImportError: deprecated alias
from autoinvo.importers.header_mapping import HeaderMapping, normalize_headers
from autoinvo.importers.models import CsvImportOptions, ImportResult, XlsxImportOptions
from autoinvo.pdf.contracts import PdfEngine
from autoinvo.pdf.exceptions import PdfGenerationError
from autoinvo.pdf.models import PdfOptions
from autoinvo.templates.contracts import TemplateData, TemplateRenderOptions, TemplateRenderer
from autoinvo.templates.exceptions import TemplateRenderError
from autoinvo.templates.service import JinjaTemplateConfig, JinjaTemplateRenderer

__all__ = [
    "AutoInvo",
    "AutoInvoError",
    "PdfEngine",
    "PdfOptions",
    "PdfGenerationError",
    "DataImporter",
    "DataImportError",
    "HeaderMapping",
    "normalize_headers",
    "ImportResult",
    "CsvImportOptions",
    "XlsxImportOptions",
    "TemplateRenderer",
    "TemplateRenderOptions",
    "TemplateData",
    "JinjaTemplateConfig",
    "JinjaTemplateRenderer",
    "TemplateRenderError",
]

__version__ = "0.1.0"
