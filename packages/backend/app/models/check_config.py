from pydantic import BaseModel


class ColumnRule(BaseModel):
    allowed_values: list[str] | None = None
    min_value: float | None = None
    max_value: float | None = None


class CheckConfig(BaseModel):
    disabled_checks: list[str] = []
    required_columns: list[str] = []
    key_columns: list[str] = []
    date_columns: list[str] = []
    amount_columns: list[str] = []
    start_date_column: str | None = None
    end_date_column: str | None = None
    price_column: str | None = None
    quantity_column: str | None = None
    total_column: str | None = None
    column_rules: dict[str, ColumnRule] = {}
    fill_rate_threshold: float = 0.5
    homogeneity_threshold: float = 0.8
    max_file_size_mb: int = 200
    outlier_method: str = "iqr"
    max_nesting_depth: int = 5
