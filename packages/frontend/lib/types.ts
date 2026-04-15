// ─── Enums ──────────────────────────────────────────────────────────
export type FileFormat =
  | "CSV"
  | "EXCEL"
  | "JSON"
  | "XML"
  | "FIXED_WIDTH"
  | "UNKNOWN";

export type Severity = "ERROR" | "WARNING" | "INFO";

export type PhaseStatus = "PASSED" | "WARNINGS" | "FAILED" | "SKIPPED";

export type ReportStatus =
  | "APPROVED"
  | "APPROVED_WITH_WARNINGS"
  | "REJECTED";

// ─── Report models ──────────────────────────────────────────────────
export interface Finding {
  severity: Severity;
  check_id: string;
  column: string | null;
  description: string;
  details: Record<string, unknown>;
  rows: number[];
}

export interface PhaseResult {
  phase: number;
  name: string;
  status: PhaseStatus;
  summary: string;
  statistics: Record<string, unknown>;
  findings: Finding[];
}

export interface Totals {
  errors: number;
  warnings: number;
  info: number;
}

export interface ValidationReport {
  file: string;
  generated_at: string;
  status: ReportStatus;
  summary: string;
  totals: Totals;
  phases: PhaseResult[];
}

// ─── Check configuration ────────────────────────────────────────────
export interface ColumnRule {
  allowed_values?: string[];
  min_value?: number;
  max_value?: number;
}

export interface CheckConfig {
  disabled_checks?: string[];
  required_columns?: string[];
  key_columns?: string[];
  date_columns?: string[];
  amount_columns?: string[];
  start_date_column?: string;
  end_date_column?: string;
  price_column?: string;
  quantity_column?: string;
  total_column?: string;
  column_rules?: Record<string, ColumnRule>;
  fill_rate_threshold?: number;
  homogeneity_threshold?: number;
  max_file_size_mb?: number;
  outlier_method?: "iqr" | "stddev";
  max_nesting_depth?: number;
}

// ─── SSE event types ────────────────────────────────────────────────
export interface CheckStartEvent {
  type: "check_start";
  check_id: string;
  phase: number;
  name: string;
}

export interface CheckCompleteEvent {
  type: "check_complete";
  check_id: string;
  phase: number;
  status: "passed" | "failed" | "warning";
  findings: Finding[];
}

export interface PhaseCompleteEvent {
  type: "phase_complete";
  phase: number;
  name: string;
  status: PhaseStatus;
  summary: string;
  statistics: Record<string, unknown>;
}

export interface CheckSkippedEvent {
  type: "check_skipped";
  check_id: string;
  phase: number;
  name: string;
  reason: string;
}

export interface PipelineStartEvent {
  type: "pipeline_start";
  total_checks: number;
}

export interface PipelineErrorEvent {
  type: "pipeline_error";
  phase: number;
  message: string;
}

export interface ValidationCompleteEvent {
  type: "validation_complete";
  report: ValidationReport;
}

export type SSEEvent =
  | PipelineStartEvent
  | CheckStartEvent
  | CheckCompleteEvent
  | PhaseCompleteEvent
  | CheckSkippedEvent
  | PipelineErrorEvent
  | ValidationCompleteEvent;

// ─── Derived frontend types ─────────────────────────────────────────
export interface ColumnCard {
  name: string;
  detected_type: string;
  fill_rate: number;
  uniqueness: number;
  is_required: boolean;
  status: "OK" | "WARNING" | "ERROR";
  findings: Finding[];
  statistics: {
    min?: number;
    max?: number;
    mean?: number;
    median?: number;
    most_frequent?: { value: string; count: number }[];
    date_range?: { min: string; max: string };
    text_length?: { min: number; max: number; mean: number };
  };
}

export type SectionStatus = "hidden" | "streaming" | "complete" | "error";

export interface SectionInfo {
  number: number;
  label: string;
  status: SectionStatus;
  phaseStatuses: PhaseStatus[];
}

export interface CheckState {
  check_id: string;
  phase: number;
  name: string;
  status: "pending" | "running" | "passed" | "failed" | "warning" | "skipped";
  findings: Finding[];
}

export type ConnectionStatus =
  | "idle"
  | "connecting"
  | "streaming"
  | "complete"
  | "error";

export interface DashboardState {
  reportId: string | null;
  file: { name: string; size: number; type: string } | null;
  connectionStatus: ConnectionStatus;
  checks: Map<string, CheckState>;
  phases: Map<number, PhaseResult>;
  sections: SectionInfo[];
  report: ValidationReport | null;
  completedChecks: number;
  totalChecks: number;
  uploadProgress: number; // 0-100, upload phase
}

// ─── Constants ──────────────────────────────────────────────────────
export const STEP_PHASES: Record<number, number[]> = {
  1: [1, 2],
  2: [3, 4],
  3: [5],
  4: [6, 7],
  5: [],
};

export const SECTION_LABELS: Record<number, string> = {
  1: "Bestandscontrole",
  2: "Veldcontrole",
  3: "Kruiscontrole",
  4: "AI-Audit",
  5: "Rapport",
};
