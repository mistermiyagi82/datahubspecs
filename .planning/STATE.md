# DataPraat Part 1 — Project State & Memory

> **Last Updated:** 2026-04-13  
> **Current Phase:** Planning (Phase 0)  
> **Status:** Ready for Phase 1 execution  

---

## Project Phase Status

| Phase | Name | Status | Started | Expected Complete | Notes |
|-------|------|--------|---------|-------------------|-------|
| 0 | Planning & Discovery | ✅ COMPLETE | 2026-04-10 | 2026-04-13 | All gap decisions documented, roadmap finalized |
| 1 | Vision & Architecture Documentation | ⏳ PENDING | — | 2026-04-20 | Ready to start |
| 2 | Core Backend Services | ⏳ PENDING | — | 2026-05-04 | Depends on Phase 1 |
| 3 | UI Components & Integration | ⏳ PENDING | — | 2026-05-18 | Depends on Phase 2 |
| 4 | Design System & Styling | ⏳ PENDING | — | 2026-05-25 | Depends on Phase 3 |
| 5 | Documentation & Verification | ⏳ PENDING | — | 2026-06-01 | Final verification and release |

---

## Gap Decisions (All Resolved ✅)

### Gap 1: Navigation Consistency ✅ IMPLEMENT
**Decision:** Always show `Stap X van 5` (canonical 5-step wizard)
- Steps 1-3 in scope: Bestandscontrole → Veldcontrole → Kruiscontrole
- Steps 4-5 placeholders for Part 3 (AI-Audit, Rapport)
- Hardcode total of 5 in navigation component

### Gap 2: Civic Curator & Civic Tip ✅ IMPLEMENT
**Decision:** Product vision is leading. Design system is supporting.
- Document "Civic Curator" persona in PRODUCT_VISION.md
- Document "Civic Tip" component as contextual guidance
- Design system provides styling tokens only (not authoritative)

### Gap 3: Input Schema Registry ✅ IMPLEMENT
**Decision:** Manual schema tagging for recurring uploads
- Users tag file with schema name after validation
- System stores: schema name, description, columns/types, upload history
- On next upload with same tag: system detects and flags structural changes
- Enables trend analysis across multiple uploads

### Gap 4: Bestand Corrigeren Button ❌ DO NOT IMPLEMENT
**Decision:** Remove from Part 1 entirely
- Part 1 is read-only and diagnostic
- File correction belongs in Part 2 (Transform & Trace)
- Users fix offline and re-upload

### Gap 5: BSN / Gemeente Lookup ❌ DO NOT IMPLEMENT
**Decision:** NO external lookups. Completely remove from scope.
- Remove "Client matching" rule from UI
- All validation stays internal, self-contained
- No external data integrations

### Gap 6: Build UI from Architecture ✅ IMPLEMENT
**Decision:** Architecture and vision documents are leading.
- UI prototypes inspire component design
- Architecture defines sequencing and flow
- Design system is styling reference only

### Gap 7: Function/Rule Registry ✅ IMPLEMENT
**Decision:** Build service discovery registry for validation functions.
- Each function self-registers with human-readable identifier
- Registry is source of truth for available validations
- Enables decoupled rule discovery and invocation

---

## Key Architectural Decisions

| Decision | Rationale | Status | Impact |
|----------|-----------|--------|--------|
| **General-purpose validation** | Applies to any CSV/data format, not municipal-only | ✅ APPROVED | Broader market applicability; no domain-specific logic |
| **48 MVP checks from framework** | Comprehensive validation without deferring core architecture | ✅ APPROVED | Clear scope for Part 1 MVP |
| **Self-registering rule functions** | Decoupled rule discovery, automatic tracking | ✅ APPROVED | Scalable rule system; no pre-registry maintenance |
| **Manual schema tagging** | Users tag datasets after upload for trend tracking | ✅ APPROVED | Enables recurring dataset support |
| **No in-place file editing** | Maintains data integrity and file hash trust | ✅ APPROVED | Users fix offline, re-upload with new hash |
| **Architecture leads design** | Technical decisions drive UI, not reverse | ✅ APPROVED | Clear authority; prevents design sprawl |
| **Product vision over design system** | Vision is authoritative; design system adapts | ✅ APPROVED | Clear priority; design system is styling only |

---

## Assumptions & Constraints

### Assumptions
1. **File parsing libraries available** — Assumes access to CSV, Excel, JSON, XML parsing libraries
2. **LLM available (Phase 7)** — Assumes access to LLM API for semantic interpretation and scoring
3. **Single-user or pre-authenticated** — No multi-tenancy or auth in Part 1
4. **Synchronous validation** — Files processed synchronously; <50MB, <10k rows assumed
5. **Modern browser environment** — Assumes modern JS/React support

### Constraints
- **No file editing:** Users fix offline, maintain hash integrity
- **48 checks only:** Non-MVP checks deferred to later phases
- **No external data:** All validation internal (no BSN/gemeente lookups)
- **No custom rules:** Validation checks are fixed in Part 1 (user-defined rules deferred to Part 2)
- **Single language:** Currently Dutch language UI (English in comments/docs)

---

## Known Blockers & Risks

| Item | Status | Mitigation |
|------|--------|-----------|
| 48 validation functions complexity | ⚠️ MEDIUM | Parallel development; strong test coverage |
| LLM latency for Phase 7 | ⚠️ MEDIUM | Async calls; fallback to heuristic if timeout |
| File format variance (edge cases) | ⚠️ MEDIUM | Prioritize CSV/Excel first; add JSON/XML if time |
| Schema registry version tracking complexity | ⚠️ LOW | Start minimal (name, columns); defer comparison logic to Phase 2 |
| Design token application (WCAG compliance) | ⚠️ LOW | Test early with contrast analyzer; document token usage |

---

## Success Criteria Tracking

### Phase 1 (Vision & Architecture)
- [ ] PRODUCT_VISION.md updated with Civic Curator, Civic Tip, Part 1/2/3 flows
- [ ] INPUT_SCHEMA_REGISTRY.md design document created
- [ ] UI_FLOW_ANALYSIS.md updated with gap resolutions
- [ ] All team agreement on architecture and design direction

### Phase 2 (Backend Services)
- [ ] Function/Rule Registry service implemented and tested
- [ ] All 48 validation functions implemented and registered
- [ ] Validation engine orchestrates phases 1-7
- [ ] Schema registry backend storing/comparing schemas
- [ ] 85% test coverage achieved

### Phase 3 (UI Components)
- [ ] 8 core components built and tested
- [ ] Upload ↔ validation engine integration working
- [ ] Real-time validation progress visible
- [ ] Error drill-down functional
- [ ] Schema selection workflow integrated

### Phase 4 (Design & Styling)
- [ ] All design tokens applied to components
- [ ] No pure line borders (colors only)
- [ ] WCAG AA color contrast verified
- [ ] Responsive layouts tested (mobile, tablet, desktop)

### Phase 5 (Documentation & Verification)
- [ ] All 48 checks working end-to-end
- [ ] Full JSON report generation tested
- [ ] E2E user journey validated
- [ ] Final documentation complete
- [ ] Ready for external review/beta

---

## Document Map

| Document | Purpose | Status | Owner |
|----------|---------|--------|-------|
| `docs/DEMO_PLAN.md` | Implementation roadmap with gap decisions | ✅ DONE | Product |
| `.planning/PROJECT.md` | Project context and scope | ✅ DONE | Product |
| `.planning/REQUIREMENTS.md` | 48 MVP checks → requirements | ✅ DONE | Product |
| `.planning/ROADMAP.md` | Phased execution timeline | ✅ DONE | Product |
| `.planning/config.json` | GSD workflow preferences | ✅ DONE | Product |
| `docs/PRODUCT_VISION.md` | Civic Curator, Part 1/2/3 architecture | ⏳ PENDING | Product |
| `docs/design/INPUT_SCHEMA_REGISTRY.md` | Schema tagging design | ⏳ PENDING | Design |
| `docs/ui/UI_FLOW_ANALYSIS.md` | Gap resolutions updated | ⏳ PENDING | Design |

---

## Team Knowledge & Context

### Product Vision
- **Core Value:** Guarantee data integrity before downstream processing
- **User Story:** Data analyst uploads file → validates → reviews report → tags schema → uploads again if needed
- **Scope:** Part 1 MVP only; Parts 2-3 TBD
- **Design Philosophy:** Civic Curator persona (editorial authority); read-only validation; no file editing

### Technical Architecture
- **48 MVP Checks:** 7 validation phases (file, structure, stats, content, consistency, statistical, AI)
- **Rule Registry:** Self-registering validation functions with human-readable IDs
- **Schema Registry:** Manual user tagging with version tracking and change detection
- **File Integrity:** No in-place editing; users fix offline and re-upload
- **Quality Status:** All results tagged for downstream use in Parts 2-3

### Design Direction
- **Design System:** `stad_valideren/DESIGN.md` provides styling tokens
- **Component Inspiration:** UI prototypes in `docs/ui/Example code/` (not authoritative)
- **Authority Order:** Architecture > Product Vision > Design System
- **Civic Tip:** Contextual guidance component (implementation TBD)

### Organizational Context
- **Project Type:** Data validation system (general-purpose, not municipal-specific)
- **Stakeholders:** Product Manager (Nathan)
- **Team Size:** 1 (to be expanded)
- **Timezone:** Europe/Amsterdam

---

## Running Notes & Decisions Journal

### 2026-04-10 — Initial Discovery
- All 7 gaps analyzed through interactive questioning
- Key insight: File hash integrity requires offline fixes, not in-place editing
- Decision: Part 1 is shippable MVP; Parts 2-3 placeholders on roadmap

### 2026-04-11 — Gap Clarifications
- Gap 2: Clarified that product vision is authoritative (not design system)
- Gap 5: Clarified that NO external lookups at all (not just simplified)
- Gap 6: Clarified that architecture drives UI decisions (not vice versa)
- Gap 7: Clarified that we ARE building a registry (not generating IDs)

### 2026-04-12 — Scope Finalization
- Confirmed: General-purpose validation system (not municipal-specific)
- Confirmed: Part 1 vertical slice is shippable; Parts 2-3 placeholders
- Confirmed: File correction only in Part 2, not Part 1
- Confirmed: No user auth, no multi-tenancy, no file editing in Part 1

### 2026-04-13 — Planning Documentation
- Created: DEMO_PLAN.md, PROJECT.md, REQUIREMENTS.md, ROADMAP.md, config.json
- All gap decisions documented with rationale
- Ready to execute Phase 1

---

## Phase 1 Execution Checklist

When ready to start Phase 1 execution, complete:

- [ ] Review this STATE.md with team
- [ ] Review ROADMAP.md and approve timeline
- [ ] Review REQUIREMENTS.md and confirm 48 MVP checks
- [ ] Assign Phase 1 tasks (Vision & Docs)
  - [ ] Update PRODUCT_VISION.md
  - [ ] Create INPUT_SCHEMA_REGISTRY.md
  - [ ] Update UI_FLOW_ANALYSIS.md
- [ ] Create initial ADRs for key decisions
- [ ] Set up development environment
- [ ] Schedule Phase 1 review/approval meeting
- [ ] Begin Phase 1 work (gsd-plan-phase 1)

---

## Living Document

This STATE.md file is a living project memory. Update it as:
- Phases complete (mark ✅ COMPLETE)
- New blockers emerge (add to Known Blockers)
- Assumptions prove wrong (document and update)
- Success metrics achieved (track progress)
- Team members added/changed (update Team Knowledge)

---

**Next Action:** Execute Phase 1 (Vision & Architecture Documentation)
