import json
import re

from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.enums import Severity
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.config import settings


class SemanticColumnsCheck(BaseCheck):
    check_id = "7.1"
    name = "Semantische kolomanalyse"
    phase = 7
    description = "Analyseert kolomnamen en voorbeeldwaarden met AI"

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        if not settings.anthropic_api_key:
            return [Finding(severity=Severity.INFO, check_id=self.check_id,
                description="AI-analyse overgeslagen: ANTHROPIC_API_KEY niet geconfigureerd")]
        if ctx.dataframe is None or ctx.dataframe.empty:
            return []
        try:
            import anthropic

            # ── Column samples ────────────────────────────────────────────────
            samples = {col: [str(v) for v in ctx.dataframe[col].dropna().unique()[:5]]
                       for col in ctx.dataframe.columns[:20]}
            columns_text = "\n".join(f"- {col}: {vals}" for col, vals in samples.items())

            # ── Phase-6 flagged columns (statistical findings) ────────────────
            all_findings = ctx.metadata.get("all_findings", [])
            phase6_findings = [
                f for f in all_findings
                if str(f.get("check_id", "")).startswith("6.")
                and f.get("severity") in ("WARNING", "ERROR")
                and f.get("column")
            ]
            flagged_columns: list[str] = list({f["column"] for f in phase6_findings})
            system_flagged_count = len(flagged_columns)

            if flagged_columns:
                flagged_text = "\n".join(f"- {col}" for col in flagged_columns)
            else:
                flagged_text = "Geen statistisch gemarkeerde kolommen."

            # ── Prompt ────────────────────────────────────────────────────────
            prompt = (
                "Je bent een data-auditor die een accountant helpt de kwaliteit van een dataset te begrijpen.\n\n"
                "TAAK 1: Schrijf een proza-verslag (5-8 zinnen) over de kolomnamen en voorbeeldwaarden.\n"
                "TAAK 2: Geef aan welke van de statistisch gemarkeerde kolommen je in je verslag bespreekt.\n\n"
                "Regels:\n"
                "- Stel observaties die een accountant direct met zijn klant kan bespreken.\n"
                "- Gebruik normale taal, geen bullet points, geen technisch jargon.\n"
                "- Begin met de meest opvallende bevinding.\n"
                "- Besteed expliciet aandacht aan de statistisch gemarkeerde kolommen als die er zijn.\n\n"
                f"Kolommen en voorbeeldwaarden:\n{columns_text}\n\n"
                f"Statistisch gemarkeerde kolommen (door algoritmen):\n{flagged_text}\n\n"
                "Geef je antwoord EXACT in dit formaat (inclusief de XML-tags):\n"
                "<narrative>\n"
                "[jouw verslag hier]\n"
                "</narrative>\n"
                "<addressed_columns>\n"
                '["kolomnaam1", "kolomnaam2"]\n'
                "</addressed_columns>"
            )

            client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
            message = client.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}],
            )
            response_text = message.content[0].text

            # ── Parse narrative ───────────────────────────────────────────────
            narrative_match = re.search(r"<narrative>(.*?)</narrative>", response_text, re.DOTALL)
            narrative = narrative_match.group(1).strip() if narrative_match else response_text.strip()

            # ── Parse addressed columns ───────────────────────────────────────
            addressed_columns: list[str] = []
            addressed_match = re.search(
                r"<addressed_columns>\s*(\[.*?\])\s*</addressed_columns>",
                response_text,
                re.DOTALL,
            )
            if addressed_match:
                try:
                    addressed_columns = json.loads(addressed_match.group(1))
                    if not isinstance(addressed_columns, list):
                        addressed_columns = []
                except (json.JSONDecodeError, ValueError):
                    addressed_columns = []

            # Only count columns that were actually in the flagged set
            addressed_and_flagged = [c for c in addressed_columns if c in flagged_columns]
            columns_addressed_count = len(addressed_and_flagged)

            # ── Store in metadata for pipeline statistics ─────────────────────
            ctx.metadata["semantic_analysis"] = narrative
            ctx.metadata["system_flagged_count"] = system_flagged_count
            ctx.metadata["columns_addressed_count"] = columns_addressed_count

            return [Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description=narrative,
                details={
                    "narrative": narrative,
                    "system_flagged_count": system_flagged_count,
                    "columns_addressed_count": columns_addressed_count,
                    "addressed_columns": addressed_and_flagged,
                },
            )]
        except Exception as e:
            return [Finding(severity=Severity.WARNING, check_id=self.check_id,
                description=f"AI-analyse mislukt: {type(e).__name__}")]
