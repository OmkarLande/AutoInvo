"""Template rendering service."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined, TemplateError, Undefined

from autoinvo.templates.contracts import (
    TemplateData,
    TemplateRenderOptions,
    TemplateRenderer,
)
from autoinvo.templates.exceptions import TemplateRenderError

BUILTIN_TEMPLATES_DIR = Path(__file__).parent / "invoices"
BUILTIN_TEMPLATES = {
    "minimal": "minimal-invoice.jinja2",
    "modern": "modern-invoice.jinja2",
    "corporate": "corporate-invoice.jinja2",
}


@dataclass(frozen=True)
class JinjaTemplateConfig:
    """Default configuration for Jinja-based template rendering."""

    template_dir: str | Path = BUILTIN_TEMPLATES_DIR
    autoescape: bool = True


class JinjaTemplateRenderer(TemplateRenderer):
    """Render templates to HTML using Jinja2.

    Built-in templates can be referenced by short name: "minimal", "modern" or "corporate".
    """

    def __init__(self, config: JinjaTemplateConfig | None = None) -> None:
        self._config = config or JinjaTemplateConfig()

    def template_dir(self, options: TemplateRenderOptions | None = None) -> Path:
        """Returns the directory templates are loaded from (used to resolve relative CSS)."""
        if options and options.template_dir is not None:
            return Path(options.template_dir).resolve()
        return Path(self._config.template_dir).resolve()

    def render(
        self,
        template_name: str,
        data: TemplateData,
        options: TemplateRenderOptions | None = None,
    ) -> str:
        strict = bool(options and options.strict_variables)
        environment = Environment(
            loader=FileSystemLoader(str(self.template_dir(options))),
            autoescape=self._config.autoescape,
            undefined=StrictUndefined if strict else Undefined,
        )
        name = BUILTIN_TEMPLATES.get(template_name, template_name)
        try:
            return environment.get_template(name).render(**data)
        except TemplateError as e:
            raise TemplateRenderError(
                f"Failed to render template '{template_name}': {e}", original_exception=e
            ) from e
