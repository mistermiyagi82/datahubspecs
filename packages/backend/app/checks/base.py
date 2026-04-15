from abc import ABC, abstractmethod

from app.models.check_config import CheckConfig
from app.models.enums import FileFormat
from app.models.file_context import FileContext
from app.models.finding import Finding


class BaseCheck(ABC):
    check_id: str
    name: str
    phase: int
    description: str
    formats: list[FileFormat] | None = None

    @abstractmethod
    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]: ...

    def applies_to(self, ctx: FileContext) -> bool:
        if self.formats is None:
            return True
        return ctx.format in self.formats
