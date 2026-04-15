import type {
  DashboardState,
  SSEEvent,
  SectionInfo,
  SectionStatus,
  ConnectionStatus,
  CheckState,
  ValidationReport,
  PhaseResult,
} from '@/lib/types';

export type DashboardAction =
  | SSEEvent
  | { type: 'UPLOAD_FILE_SELECT'; file: File }
  | { type: 'UPLOAD_START'; file: File; reportId: string }
  | { type: 'UPLOAD_PROGRESS'; progress: number }
  | { type: 'CONNECTION_STATUS'; status: ConnectionStatus }
  | { type: 'LOAD_REPORT'; report: ValidationReport };

function createSections(): SectionInfo[] {
  const labels: Record<number, string> = {
    1: 'Bestandscontrole',
    2: 'Veldcontrole',
    3: 'Kruiscontrole',
    4: 'AI-Audit',
    5: 'Rapport',
  };
  return [1, 2, 3, 4, 5].map((n) => ({
    number: n,
    label: labels[n],
    status: 'hidden' as SectionStatus,
    phaseStatuses: [],
  }));
}

const STEP_PHASE_MAP: Record<number, number[]> = {
  1: [1, 2],
  2: [3, 4],
  3: [5],
  4: [6, 7],
  5: [],
};

function sectionForPhase(phase: number): number | null {
  for (const [section, phases] of Object.entries(STEP_PHASE_MAP)) {
    if (phases.includes(phase)) return Number(section);
  }
  return null;
}

function allPhasesComplete(
  sectionNumber: number,
  phases: Map<number, PhaseResult>
): boolean {
  const required = STEP_PHASE_MAP[sectionNumber];
  if (required.length === 0) return false;
  return required.every((p) => phases.has(p));
}

function deriveSectionStatus(
  sectionNumber: number,
  phases: Map<number, PhaseResult>
): SectionStatus {
  const required = STEP_PHASE_MAP[sectionNumber];
  if (required.length === 0) return 'hidden';

  const results = required.map((p) => phases.get(p)).filter(Boolean) as PhaseResult[];
  if (results.length === 0) return 'hidden';

  if (results.some((r) => r.status === 'FAILED')) return 'error';
  if (results.length === required.length) return 'complete';
  return 'streaming';
}

export function initialDashboardState(): DashboardState {
  return {
    reportId: null,
    file: null,
    connectionStatus: 'idle',
    checks: new Map(),
    phases: new Map(),
    sections: createSections(),
    report: null,
    completedChecks: 0,
    totalChecks: 0,
    uploadProgress: 0,
  };
}

export function dashboardReducer(
  state: DashboardState,
  action: DashboardAction
): DashboardState {
  switch (action.type) {
    case 'UPLOAD_FILE_SELECT': {
      return {
        ...initialDashboardState(),
        file: { name: action.file.name, size: action.file.size, type: action.file.type },
        connectionStatus: 'connecting',
        uploadProgress: 0,
      };
    }

    case 'UPLOAD_START': {
      const newState = initialDashboardState();
      return {
        ...newState,
        reportId: action.reportId,
        file: {
          name: action.file.name,
          size: action.file.size,
          type: action.file.type,
        },
        connectionStatus: 'connecting',
        uploadProgress: 100,
        sections: newState.sections.map((s) =>
          s.number === 1 ? { ...s, status: 'streaming' as SectionStatus } : s
        ),
      };
    }

    case 'UPLOAD_PROGRESS': {
      return { ...state, uploadProgress: action.progress };
    }

    case 'CONNECTION_STATUS': {
      return { ...state, connectionStatus: action.status };
    }

    case 'LOAD_REPORT': {
      const report = action.report;
      const phases = new Map<number, PhaseResult>();
      const checks = new Map<string, CheckState>();

      for (const phase of report.phases) {
        phases.set(phase.phase, phase);
        for (const finding of phase.findings) {
          const existing = checks.get(finding.check_id);
          if (existing) {
            existing.findings.push(finding);
          } else {
            checks.set(finding.check_id, {
              check_id: finding.check_id,
              phase: phase.phase,
              name: finding.check_id,
              status: finding.severity === 'ERROR' ? 'failed' : finding.severity === 'WARNING' ? 'warning' : 'passed',
              findings: [finding],
            });
          }
        }
      }

      const sections = createSections().map((s) => {
        if (s.number === 5) {
          return { ...s, status: 'complete' as SectionStatus, phaseStatuses: [] };
        }
        const required = STEP_PHASE_MAP[s.number];
        const sectionPhases = required.map((p) => phases.get(p)).filter(Boolean) as PhaseResult[];
        if (sectionPhases.length === 0) return s;

        const status = deriveSectionStatus(s.number, phases);
        return {
          ...s,
          status,
          phaseStatuses: sectionPhases.map((p) => p.status),
        };
      });

      return {
        ...state,
        reportId: state.reportId,
        connectionStatus: 'complete',
        checks,
        phases,
        sections,
        report,
        completedChecks: checks.size,
        totalChecks: checks.size,
      };
    }

    case 'pipeline_start': {
      return { ...state, totalChecks: action.total_checks, completedChecks: 0 };
    }

    case 'check_start': {
      const checks = new Map(state.checks);
      checks.set(action.check_id, {
        check_id: action.check_id,
        phase: action.phase,
        name: action.name,
        status: 'running',
        findings: [],
      });

      const sectionNum = sectionForPhase(action.phase);
      const sections = state.sections.map((s) => {
        if (s.number === sectionNum && s.status === 'hidden') {
          return { ...s, status: 'streaming' as SectionStatus };
        }
        return s;
      });

      return { ...state, checks, sections };
    }

    case 'check_complete': {
      const checks = new Map(state.checks);
      const existing = checks.get(action.check_id);
      checks.set(action.check_id, {
        check_id: action.check_id,
        phase: action.phase,
        name: existing?.name ?? action.check_id,
        status: action.status,
        findings: action.findings,
      });

      return {
        ...state,
        checks,
        completedChecks: state.completedChecks + 1,
      };
    }

    case 'check_skipped': {
      const checks = new Map(state.checks);
      const existing = checks.get(action.check_id);
      checks.set(action.check_id, {
        check_id: action.check_id,
        phase: action.phase,
        name: existing?.name ?? action.name ?? action.check_id,
        status: 'skipped',
        findings: [],
      });

      return {
        ...state,
        checks,
        completedChecks: state.completedChecks + 1,
      };
    }

    case 'phase_complete': {
      const phases = new Map(state.phases);
      phases.set(action.phase, {
        phase: action.phase,
        name: action.name,
        status: action.status,
        summary: action.summary,
        statistics: action.statistics,
        findings: [],
      });

      const sectionNum = sectionForPhase(action.phase);
      const sections = state.sections.map((s) => {
        if (s.number === sectionNum) {
          const status = deriveSectionStatus(s.number, phases);
          const required = STEP_PHASE_MAP[s.number];
          const sectionPhases = required
            .map((p) => phases.get(p))
            .filter(Boolean) as PhaseResult[];
          return {
            ...s,
            status,
            phaseStatuses: sectionPhases.map((p) => p.status),
          };
        }
        return s;
      });

      return { ...state, phases, sections };
    }

    case 'pipeline_error': {
      const sectionNum = sectionForPhase(action.phase);
      const sections = state.sections.map((s) => {
        if (s.number === sectionNum) {
          return { ...s, status: 'error' as SectionStatus };
        }
        return s;
      });

      return {
        ...state,
        connectionStatus: 'error',
        sections,
      };
    }

    case 'validation_complete': {
      const sections = state.sections.map((s) => {
        if (s.number === 5) {
          return { ...s, status: 'complete' as SectionStatus };
        }
        return s;
      });

      return {
        ...state,
        report: action.report,
        connectionStatus: 'complete',
        sections,
      };
    }

    default:
      return state;
  }
}
