import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

from research.build_site_data import OUTPUT_PATH, build_payload, render_js

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_TABS = ("Играть", "История", "Правила", "Источники", "Эксперимент")


class SiteMarkup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.targets = []
        self.tabs = []
        self.panels = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if attributes.get("id"):
            self.ids.add(attributes["id"])
        if tag in {"a", "iframe", "script"}:
            target = attributes.get("href") or attributes.get("src")
            if target:
                self.targets.append(target)
        if attributes.get("role") == "tab":
            self.tabs.append(attributes)
        if attributes.get("role") == "tabpanel":
            self.panels.append(attributes)


class SiteStructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.lab = (ROOT / "digital_lab.html").read_text(encoding="utf-8")
        cls.markup = SiteMarkup()
        cls.markup.feed(cls.html)
        cls.payload = build_payload()
        cls.dynamic_source_ids = {
            f"source-{source['ID']}" for source in cls.payload["sources"]
        }

    def test_internal_links_and_local_assets_resolve(self):
        for target in self.markup.targets:
            parsed = urlparse(target)
            if parsed.scheme or target.startswith("mailto:"):
                continue
            if parsed.path:
                self.assertTrue((ROOT / parsed.path).is_file(), target)
            if parsed.fragment and parsed.path in {"", "index.html"}:
                self.assertIn(parsed.fragment, self.markup.ids | self.dynamic_source_ids, target)

    def test_five_accessible_tabs_switch_independent_panels(self):
        self.assertEqual(len(self.markup.tabs), 5)
        self.assertEqual(
            tuple("".join(self._tab_text(tab["id"])) for tab in self.markup.tabs),
            EXPECTED_TABS,
        )
        self.assertEqual(len(self.markup.panels), 5)
        self.assertEqual(self.markup.tabs[0]["aria-selected"], "true")
        self.assertEqual(self.markup.tabs[0]["tabindex"], "0")
        self.assertIn("activate(name,focus=false)", self.html)
        self.assertIn("ArrowRight", self.html)
        self.assertIn("ArrowLeft", self.html)
        for name in ("play", "history", "rules", "sources", "experiment"):
            self.assertIn(f'id="panel-{name}"', self.html)

    def _tab_text(self, tab_id):
        start = self.html.index(f'id="{tab_id}"')
        end = self.html.index(">", start)
        label = self.html[end + 1:self.html.index("</button>", end)]
        return (label,)

    def test_play_tab_opens_working_game_first(self):
        self.assertLess(self.html.index('id="panel-play"'), self.html.index('id="panel-history"'))
        self.assertIn('digital_lab.html?game=1&amp;embed=1', self.html)
        self.assertIn('title="Игровая доска с управлением и счётом"', self.html)
        self.assertIn("Начать партию", self.html)
        self.assertIn('data-start-game="standard"', self.html)
        self.assertIn('data-start-game="tutorial"', self.html)
        self.assertIn('id="exit-game"', self.html)
        self.assertIn("diagramma-exhibit-ready", self.html)
        self.assertIn('hidden></iframe>', self.html)
        self.assertNotIn("if(exhibitionGame)setupRandom();", self.lab)
        self.assertIn("Партия началась. Ход белых.", self.lab)
        self.assertIn("Учебный сценарий захвата", self.lab)
        self.assertIn("Browser PRNG не совпадает с Python seed-for-seed", self.lab)
        self.assertIn("diagramma-exhibit-height", self.lab)

    def test_rules_follow_playable_model_and_explain_core_actions(self):
        steps = (
            "Доска и фишки",
            "Чья очередь",
            "Выбрать и сходить",
            "Два режима движения",
            "Захват фишки",
            "Как выиграть",
            "Блокировка и ничья",
            "Новая партия и выход",
        )
        positions = [self.html.index(step, self.html.index('id="panel-rules"')) for step in steps]
        self.assertEqual(positions, sorted(positions))
        for detail in (
            "Adjacent:</b> на одну свободную клетку",
            "Rook:</b> на любую свободную клетку",
            "четыре ортогональных направления",
            "обе заблокированы — ничья",
            "Лимит партии — 200 ходов",
            "Схема реконструкции · ход белых и результат захвата",
            "игровое соглашение проекта",
        ):
            self.assertIn(detail, self.html)

    def test_history_and_rules_keep_evidence_distinct_from_hypotheses(self):
        for term in ("diagrammismos", "Polis", "Cross-Lines", "Five Lines", "Naumachia"):
            self.assertIn(term, self.html)
        self.assertIn("не является консенсусом", self.html)
        self.assertIn("Max Nelson", self.html)
        for status in ("attested", "inferred", "hypothesis", "experimental"):
            self.assertIn(status, self.html)
        self.assertIn("засвидетельствовано", self.html)
        self.assertIn("научная гипотеза", self.html)
        self.assertIn("игровое соглашение", self.html)
        self.assertIn("data-source-id=\"P1\"", self.html)
        self.assertIn("data-source-id=\"S1\"", self.html)

    def test_sources_are_rendered_from_registry_with_claim_limits(self):
        self.assertIn("source.Status", self.html)
        self.assertIn("source.URL", self.html)
        self.assertIn("note.says", self.html)
        self.assertIn("note.inference", self.html)
        self.assertIn("note.limit", self.html)
        self.assertIn("source-search", self.html)
        self.assertIn("source-kind", self.html)
        self.assertEqual(len(self.payload["sources"]), 23)

    def test_experiment_panel_distinguishes_csv_from_playable_game(self):
        for identifier in ("chart", "adjacent-terminal", "rook-terminal", "adjacent-censored", "rook-censored"):
            self.assertIn(f'id="{identifier}"', self.html)
        self.assertIn("simulation_v2_500x2.csv", self.html)
        self.assertIn("не являются частотой исторических побед", self.html)
        self.assertIn("event.source!==frame.contentWindow", self.html)

    def test_generated_javascript_matches_current_csv_and_registry(self):
        self.assertTrue(OUTPUT_PATH.is_file(), "Run research/build_site_data.py first")
        self.assertEqual(
            OUTPUT_PATH.read_text(encoding="utf-8"),
            render_js(self.payload),
        )


if __name__ == "__main__":
    unittest.main()
