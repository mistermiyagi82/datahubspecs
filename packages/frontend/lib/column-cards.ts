import type { ColumnCard, PhaseResult, CheckConfig, Finding } from '@/lib/types';

export function buildColumnCards(
  phases: Map<number, PhaseResult>,
  config: CheckConfig
): ColumnCard[] {
  const phase2 = phases.get(2);
  const phase3 = phases.get(3);
  const phase4 = phases.get(4);

  // Get column names from Phase 2 statistics
  const columnNames: string[] =
    (phase2?.statistics?.column_names as string[] | undefined) ?? [];

  if (columnNames.length === 0) return [];

  const requiredColumns = new Set(config.required_columns ?? []);

  // Gather Phase 3 findings by column
  const phase3Findings = new Map<string, Finding[]>();
  if (phase3) {
    for (const f of phase3.findings) {
      if (f.column) {
        const existing = phase3Findings.get(f.column) ?? [];
        existing.push(f);
        phase3Findings.set(f.column, existing);
      }
    }
  }

  // Also gather from Phase 3 checks that may have been stored elsewhere
  // Phase 3 check_complete findings are accumulated in the phase result

  // Gather Phase 4 findings by column
  const phase4Findings = new Map<string, Finding[]>();
  if (phase4) {
    for (const f of phase4.findings) {
      if (f.column) {
        const existing = phase4Findings.get(f.column) ?? [];
        existing.push(f);
        phase4Findings.set(f.column, existing);
      }
    }
  }

  return columnNames.map((name) => {
    const statsFindings = phase3Findings.get(name) ?? [];
    const validationFindings = phase4Findings.get(name) ?? [];

    // Extract stats from Phase 3 findings
    let fill_rate = 0;
    let detected_type = 'onbekend';
    let uniqueness = 0;
    const statistics: ColumnCard['statistics'] = {};

    for (const f of statsFindings) {
      if (f.check_id === '3.1' && f.details.fill_rate != null) {
        fill_rate = f.details.fill_rate as number;
      }
      if (f.check_id === '3.2' && f.details.detected_type) {
        detected_type = f.details.detected_type as string;
      }
      if (f.check_id === '3.3' && f.details.uniqueness_rate != null) {
        uniqueness = f.details.uniqueness_rate as number;
      }
      if (f.check_id === '3.5') {
        if (f.details.min != null) statistics.min = f.details.min as number;
        if (f.details.max != null) statistics.max = f.details.max as number;
        if (f.details.mean != null) statistics.mean = f.details.mean as number;
        if (f.details.median != null) statistics.median = f.details.median as number;
      }
      if (f.check_id === '3.6') {
        if (f.details.min_date && f.details.max_date) {
          statistics.date_range = {
            min: f.details.min_date as string,
            max: f.details.max_date as string,
          };
        }
      }
      if (f.check_id === '3.7') {
        if (f.details.min_length != null) {
          statistics.text_length = {
            min: f.details.min_length as number,
            max: f.details.max_length as number,
            mean: f.details.mean_length as number,
          };
        }
      }
      if (f.check_id === '3.4' && f.details.top_values) {
        statistics.most_frequent = f.details.top_values as {
          value: string;
          count: number;
        }[];
      }
    }

    // Determine status from Phase 4 findings
    let status: ColumnCard['status'] = 'OK';
    if (validationFindings.some((f) => f.severity === 'ERROR')) {
      status = 'ERROR';
    } else if (validationFindings.some((f) => f.severity === 'WARNING')) {
      status = 'WARNING';
    }

    return {
      name,
      detected_type,
      fill_rate,
      uniqueness,
      is_required: requiredColumns.has(name),
      status,
      findings: validationFindings,
      statistics,
    };
  });
}
