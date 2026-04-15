import type {
  SSEEvent,
  Finding,
  PhaseStatus,
  ValidationReport,
} from '@/lib/types';

function delay(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function randomDelay(): number {
  return 50 + Math.random() * 150;
}

function finding(
  severity: 'ERROR' | 'WARNING' | 'INFO',
  checkId: string,
  column: string | null,
  description: string,
  rows: number[] = [],
  details: Record<string, unknown> = {}
): Finding {
  return { severity, check_id: checkId, column, description, details, rows };
}

const PHASE_1_CHECKS = [
  { id: '1.1', name: 'Bestand bestaat' },
  { id: '1.2', name: 'Formaat herkenning' },
  { id: '1.3', name: 'Niet leeg' },
  { id: '1.4', name: 'Encoding detectie' },
  { id: '1.5', name: 'Delimiter detectie' },
  { id: '1.6', name: 'Structurele integriteit' },
  { id: '1.7', name: 'Bestandsgrootte' },
  { id: '1.8', name: 'Kolombreedtes gedefinieerd' },
  { id: '1.9', name: 'Herhalend element bepaald' },
  { id: '1.10', name: 'Root-type herkend' },
];

const PHASE_2_CHECKS = [
  { id: '2.1', name: 'Kolomtitels valide' },
  { id: '2.2', name: 'Consistent kolomaantal' },
  { id: '2.3', name: 'Lege rijen & kolommen' },
  { id: '2.4', name: 'Afmetingen bestand' },
  { id: '2.5', name: 'Tabbladen gevalideerd' },
  { id: '2.6', name: 'Verborgen rijen & kolommen' },
  { id: '2.7', name: 'Consistente arraystructuur' },
  { id: '2.8', name: 'Geen dubbele sleutelnamen' },
  { id: '2.9', name: 'Nesting-diepte acceptabel' },
  { id: '2.10', name: 'Samengevoegde cellen' },
  { id: '2.11', name: 'Formules in cellen' },
  { id: '2.12', name: 'Herhaalde headerrijen' },
  { id: '2.13', name: 'Signalen van handmatige bewerking' },
];

const COLUMNS = [
  'bsn', 'gemeente_code', 'product_categorie', 'kosten_totaal',
  'begindatum', 'einddatum', 'geboortedatum', 'postcode',
  'aanbieder_naam', 'status',
];

export async function* generateMockEvents(): AsyncGenerator<SSEEvent> {
  const allChecks = [...PHASE_1_CHECKS, ...PHASE_2_CHECKS];
  yield { type: 'pipeline_start', total_checks: allChecks.length };

  // Phase 1
  for (const check of PHASE_1_CHECKS) {
    yield { type: 'check_start', check_id: check.id, phase: 1, name: check.name };
    await delay(randomDelay());

    const findings: Finding[] = [];
    let status: 'passed' | 'failed' | 'warning' = 'passed';

    if (check.id === '1.4') {
      status = 'warning';
      findings.push(
        finding('WARNING', '1.4', null, 'Latin-1 tekens gedetecteerd op 3 posities', [14, 892, 3001], {
          encoding: 'UTF-8',
          issues: 3,
        })
      );
    }
    // Skip format-specific checks for CSV mock
    if (['1.8', '1.9', '1.10'].includes(check.id)) {
      yield { type: 'check_skipped', check_id: check.id, phase: 1, name: check.name, reason: 'Niet van toepassing voor CSV-bestanden' };
      await delay(randomDelay());
      continue;
    }

    yield { type: 'check_complete', check_id: check.id, phase: 1, status, findings };
    await delay(randomDelay());
  }

  yield {
    type: 'phase_complete',
    phase: 1,
    name: 'Bestandscontrole',
    status: 'WARNINGS' as PhaseStatus,
    summary: 'Bestand is leesbaar. 1 waarschuwing: encoding issues.',
    statistics: { encoding: 'UTF-8', delimiter: ';', file_size_mb: 12.4 },
  };
  await delay(100);

  // Phase 2
  for (const check of PHASE_2_CHECKS) {
    yield { type: 'check_start', check_id: check.id, phase: 2, name: check.name };
    await delay(randomDelay());

    if (['2.5', '2.6', '2.7', '2.8', '2.9', '2.10', '2.11', '2.13'].includes(check.id)) {
      yield { type: 'check_skipped', check_id: check.id, phase: 2, name: check.name, reason: 'Niet van toepassing voor CSV-bestanden' };
      await delay(randomDelay());
      continue;
    }

    const findings: Finding[] = [];
    let status: 'passed' | 'failed' | 'warning' = 'passed';

    if (check.id === '2.3') {
      status = 'warning';
      findings.push(
        finding('WARNING', '2.3', null, '2 volledig lege rijen gevonden', [4501, 8923])
      );
    }

    yield { type: 'check_complete', check_id: check.id, phase: 2, status, findings };
    await delay(randomDelay());
  }

  yield {
    type: 'phase_complete',
    phase: 2,
    name: 'Structuurherkenning',
    status: 'WARNINGS' as PhaseStatus,
    summary: '12.482 rijen, 18 kolommen. 2 lege rijen.',
    statistics: {
      row_count: 12482,
      column_count: 18,
      column_names: COLUMNS,
      empty_rows: [4501, 8923],
    },
  };
  await delay(100);

  // Phase 3 — Descriptive stats
  const phase3Checks = [
    { id: '3.1', name: 'Vulgraad per kolom' },
    { id: '3.2', name: 'Datatype detectie' },
    { id: '3.3', name: 'Uniciteit per kolom' },
    { id: '3.4', name: 'Frequentste waarden' },
    { id: '3.5', name: 'Numerieke statistieken' },
    { id: '3.6', name: 'Datumbereik' },
    { id: '3.7', name: 'Tekstlengte' },
  ];

  for (const check of phase3Checks) {
    yield { type: 'check_start', check_id: check.id, phase: 3, name: check.name };
    await delay(randomDelay());

    const findings: Finding[] = [];

    if (check.id === '3.1') {
      const fillRates: Record<string, number> = {
        bsn: 1.0, gemeente_code: 1.0, product_categorie: 0.98,
        kosten_totaal: 0.95, begindatum: 1.0, einddatum: 0.99,
        geboortedatum: 0.96, postcode: 0.88, aanbieder_naam: 1.0, status: 1.0,
      };
      for (const [col, rate] of Object.entries(fillRates)) {
        findings.push(finding('INFO', '3.1', col, `Vulgraad: ${(rate * 100).toFixed(0)}%`, [], { fill_rate: rate }));
      }
    }
    if (check.id === '3.2') {
      const types: Record<string, string> = {
        bsn: 'tekst', gemeente_code: 'tekst', product_categorie: 'tekst',
        kosten_totaal: 'getal', begindatum: 'datum', einddatum: 'datum',
        geboortedatum: 'datum', postcode: 'tekst', aanbieder_naam: 'tekst', status: 'tekst',
      };
      for (const [col, dtype] of Object.entries(types)) {
        findings.push(finding('INFO', '3.2', col, `Gedetecteerd type: ${dtype}`, [], { detected_type: dtype }));
      }
    }
    if (check.id === '3.3') {
      const uniq: Record<string, number> = {
        bsn: 0.97, gemeente_code: 0.02, product_categorie: 0.01,
        kosten_totaal: 0.85, begindatum: 0.12, einddatum: 0.14,
        geboortedatum: 0.31, postcode: 0.45, aanbieder_naam: 0.03, status: 0.001,
      };
      for (const [col, rate] of Object.entries(uniq)) {
        findings.push(finding('INFO', '3.3', col, `Uniciteit: ${(rate * 100).toFixed(0)}%`, [], { uniqueness_rate: rate }));
      }
    }

    yield { type: 'check_complete', check_id: check.id, phase: 3, status: 'passed', findings };
    await delay(randomDelay());
  }

  yield {
    type: 'phase_complete',
    phase: 3,
    name: 'Beschrijvende Statistiek',
    status: 'PASSED' as PhaseStatus,
    summary: 'Statistieken berekend voor 10 kolommen.',
    statistics: {},
  };
  await delay(100);

  // Phase 4 — Content validation
  const phase4Checks = [
    { id: '4.1', name: 'Lege en schijnbaar gevulde cellen' },
    { id: '4.2', name: 'Verplichte kolommen altijd gevuld' },
    { id: '4.3', name: 'Juist soort waarde in elke kolom' },
    { id: '4.4', name: 'Geldige en consistente datums' },
    { id: '4.5', name: 'Getallen zonder opmaakvuil' },
    { id: '4.11', name: 'Waarde staat op de toegestane lijst' },
    { id: '4.12', name: 'Waarde buiten toegestaan bereik' },
    { id: '4.13', name: 'Dubbele rijen en sleutels' },
    { id: '4.16', name: 'Bekende placeholder- en standaardwaarden' },
    { id: '4.17', name: 'Getalnotatie-ambiguiteit' },
    { id: '4.18', name: 'Voorloopnullen verloren' },
    { id: '4.19', name: 'Inconsistente schrijfwijze en witruimte' },
  ];

  for (const check of phase4Checks) {
    yield { type: 'check_start', check_id: check.id, phase: 4, name: check.name };
    await delay(randomDelay());

    const findings: Finding[] = [];
    let status: 'passed' | 'failed' | 'warning' = 'passed';

    if (check.id === '4.3') {
      status = 'warning';
      findings.push(
        finding('WARNING', '4.3', 'kosten_totaal', 'Tekst in numerieke kolom', [102, 5431, 8890], {
          expected_type: 'getal',
          found_values: ['N/A', 'nvt', '-'],
        })
      );
    }
    if (check.id === '4.4') {
      status = 'failed';
      findings.push(
        finding('ERROR', '4.4', 'begindatum', '12 ongeldige datums gevonden', [23, 45, 67, 89, 123, 456, 789, 1011, 1213, 1415, 1617, 1819], {
          invalid_format: 'DD/MM/YYYY gemixed met YYYY-MM-DD',
        })
      );
    }
    if (check.id === '4.12') {
      status = 'failed';
      findings.push(
        finding('ERROR', '4.12', 'kosten_totaal', '12 negatieve waarden gevonden', [201, 402, 603, 804, 1005, 1206, 1407, 1608, 1809, 2010, 2211, 2412], {
          min_allowed: 0,
          found_min: -4500,
        })
      );
    }
    if (check.id === '4.16') {
      status = 'warning';
      findings.push(
        finding('WARNING', '4.16', 'geboortedatum', '142x "1900-01-01" (placeholder)', [5, 12, 19, 26, 33], {
          placeholder_value: '1900-01-01',
          count: 142,
        })
      );
    }
    if (check.id === '4.18') {
      status = 'warning';
      findings.push(
        finding('WARNING', '4.18', 'postcode', 'Mogelijke voorloopnullen verloren (4-cijferig i.p.v. 6)', [100, 200, 300], {
          example_values: ['1234', '567', '89'],
        })
      );
    }

    yield { type: 'check_complete', check_id: check.id, phase: 4, status, findings };
    await delay(randomDelay());
  }

  yield {
    type: 'phase_complete',
    phase: 4,
    name: 'Inhoudsvalidatie',
    status: 'FAILED' as PhaseStatus,
    summary: '24 fouten en 5 waarschuwingen in inhoudsvalidatie.',
    statistics: {},
  };
  await delay(100);

  // Phase 5 — Cross-validation
  const phase5Checks = [
    { id: '5.1', name: 'Chronologie data' },
    { id: '5.2', name: 'Bedragen kloppen (P x Q = Totaal)' },
  ];

  for (const check of phase5Checks) {
    yield { type: 'check_start', check_id: check.id, phase: 5, name: check.name };
    await delay(randomDelay() * 2);

    const findings: Finding[] = [];
    let status: 'passed' | 'failed' | 'warning' = 'passed';

    if (check.id === '5.1') {
      status = 'failed';
      findings.push(
        finding('ERROR', '5.1', null, 'Einddatum voor begindatum op 124 rijen', [50, 100, 150, 200, 250], {
          affected_count: 124,
          start_col: 'begindatum',
          end_col: 'einddatum',
        })
      );
    }

    yield { type: 'check_complete', check_id: check.id, phase: 5, status, findings };
    await delay(randomDelay());
  }

  yield {
    type: 'phase_complete',
    phase: 5,
    name: 'Consistentiecontroles',
    status: 'FAILED' as PhaseStatus,
    summary: '124 chronologische inconsistenties.',
    statistics: {},
  };
  await delay(100);

  // Phase 6 — Statistical analysis
  const phase6Checks = [
    { id: '6.1', name: 'Uitbijterdetectie' },
    { id: '6.2', name: 'Homogeniteitsanalyse' },
  ];

  for (const check of phase6Checks) {
    yield { type: 'check_start', check_id: check.id, phase: 6, name: check.name };
    await delay(randomDelay() * 3);

    const findings: Finding[] = [];
    let status: 'passed' | 'failed' | 'warning' = 'passed';

    if (check.id === '6.1') {
      status = 'warning';
      findings.push(
        finding('WARNING', '6.1', 'kosten_totaal', '3 extreem hoge uitbijters gedetecteerd', [5001, 8234, 11002], {
          outlier_values: [980000, 1200000, 2100000],
          method: 'IQR',
        })
      );
    }

    yield { type: 'check_complete', check_id: check.id, phase: 6, status, findings };
    await delay(randomDelay());
  }

  yield {
    type: 'phase_complete',
    phase: 6,
    name: 'Statistische Analyse',
    status: 'WARNINGS' as PhaseStatus,
    summary: '3 uitbijters in kosten_totaal.',
    statistics: { quality_score: 74 },
  };
  await delay(100);

  // Phase 7 — Intelligent analysis
  const phase7Checks = [
    { id: '7.1', name: 'Kolominterpretatie' },
    { id: '7.2', name: 'Schemaherkenning' },
  ];

  for (const check of phase7Checks) {
    yield { type: 'check_start', check_id: check.id, phase: 7, name: check.name };
    await delay(randomDelay() * 3);

    const findings: Finding[] = [];

    if (check.id === '7.1') {
      findings.push(
        finding('INFO', '7.1', 'bsn', 'Gedetecteerd als Burgerservicenummer', [], {
          semantic_type: 'BSN',
          confidence: 0.95,
        })
      );
    }

    yield { type: 'check_complete', check_id: check.id, phase: 7, status: 'passed', findings };
    await delay(randomDelay());
  }

  yield {
    type: 'phase_complete',
    phase: 7,
    name: 'Intelligente Analyse',
    status: 'PASSED' as PhaseStatus,
    summary: 'Kolominterpretatie en schemaherkenning voltooid.',
    statistics: {},
  };
  await delay(100);

  // Final report
  const report: ValidationReport = {
    file: 'jeugdzorg_2024_q4.csv',
    generated_at: new Date().toISOString(),
    status: 'APPROVED_WITH_WARNINGS',
    summary:
      'Bestand bevat 12.482 rijen en 18 kolommen. 3 kolommen met vulproblemen, 12 datumfouten en 124 chronologische inconsistenties gedetecteerd. Kwaliteitsscore: 74/100.',
    totals: { errors: 136, warnings: 17, info: 23 },
    phases: [],
  };

  yield { type: 'validation_complete', report };
}
