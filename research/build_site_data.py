"""Build static website data from the preserved simulation CSV and source registry."""

import csv
import json
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
CSV_PATH = HERE / "simulation_v2_500x2.csv"
SOURCES_PATH = HERE / "source_registry.csv"
OUTPUT_PATH = HERE / "site_data.js"
MODES = ("adjacent", "rook")
REASONS = ("no_pieces", "no_legal_move", "turn_cap")
EXHIBIT_NOTES = {
    "P1": {
        "says": "Матрица доказательств связывает Pollux IX.98 с описанием Polis на сетчатых полях и захватом фишки противоположного цвета между двумя своими.",
        "inference": "Это основание для сравнения с Polis-like моделью. Использование того же правила для Cross-Lines — интерпретация, не прямое свидетельство.",
        "limit": "Локус не устанавливает тождество игр, размер 8×8, дальность хода, стартовую расстановку или условие победы.",
    },
    "P2": {
        "says": "Pollux VII.206 помещает термины diagrammizein / diagrammismos в перечень игр случая.",
        "inference": "Запись позволяет исследовать связь названия с категорией игр случая.",
        "limit": "Место в перечне само по себе не доказывает, что в каждой партии или версии бросали кости.",
    },
    "P3": {
        "says": "Фрагмент Philemon 175 K.-A. известен через более позднюю передачу; реестр отдельно ставит вопрос, называет ли он игру или использует общий глагол.",
        "inference": "Его следует учитывать в истории терминов вместе с указанием на опосредованную передачу.",
        "limit": "Фрагмент не является полным сводом правил; его точный терминологический смысл требует проверки текста и контекста.",
    },
    "P4": {
        "says": "Реестр описывает fr. 1.16–17 как свидетельство о шестидесяти белых и чёрных фишках и полях доски, переданное через Eustathius.",
        "inference": "Деление на 30 фишек каждой стороны — расчётное допущение для этой игровой версии.",
        "limit": "Текст не задаёт нашей точной стартовой раскладки и сам по себе не подтверждает движение или критерий победы.",
    },
    "P5": {
        "says": "Eustathius — византийский комментатор XII века, через которого передаются фрагменты Suetonius; реестр требует различать цитату и поздний комментарий.",
        "inference": "Свидетельство помогает проследить передачу текста, но его слои нужно оценивать раздельно.",
        "limit": "Для указанных томов издательские страницы ещё требуют сверки; источник не является современным игре руководством.",
    },
    "P6": {
        "says": "Лексикон Photius, δ 301, глоссирует διαγραμμίζειν как игру на линиях.",
        "inference": "Глосса важна для истории слов, связанных с линиями и игрой.",
        "limit": "Она не даёт полной инструкции и не устанавливает, какой конкретно доске или игре соответствует название.",
    },
    "P7": {
        "says": "Hesychius, δ 978 (сравнить π 2020), — лексикографическая запись; точный смысл глосс и число фишек реестр предлагает перепроверить.",
        "inference": "Свидетельство может уточнять передачу игровых терминов и чисел после проверки издания.",
        "limit": "До такой проверки глоссу нельзя превращать в доказательство точных правил, раскладки или тождества игр.",
    },
    "P8": {
        "says": "Реестр указывает Moeris, Atticist Lexicon π 51 как лексикографическую запись о терминах, связываемых с настольной игрой, diagrammizein и naumachia.",
        "inference": "Запись может быть сопоставлена с аргументом Nelson о связи терминов; сама такая связь остаётся предметом интерпретации.",
        "limit": "Локус не даёт полного описания игры. Реестр рекомендует проверять точную терминологию по цитируемому тексту Nelson.",
    },
    "S1": {
        "says": "Max Nelson (2020) предлагает рассматривать связи нескольких названий через возможные игры или варианты; отдельно обсуждает линию Polis / Cross-Lines и Five Lines / Naumachia.",
        "inference": "Это одна научная схема идентификации, которую можно сравнивать с альтернативами.",
        "limit": "Предложение не является консенсусом и не превращает модельные правила в прямое античное свидетельство.",
    },
    "S2": {
        "says": "Stephen Kidd (2017) рассматривает Pente Grammai и «Holy Line»; реестр указывает на осторожную альтернативу и пределы вывода о Polis.",
        "inference": "Эта работа напоминает, что атрибуция досок и названий остаётся предметом спора.",
        "limit": "Статья не подтверждает, что Pente Grammai, Polis и Cross-Lines — одна игра.",
    },
    "S3": {
        "says": "Dasen и Gavin (2022), особенно указанные в реестре страницы 280–282, обсуждают терминологию и интерпретацию Nelson.",
        "inference": "Современные идентификации следует читать в контексте историографии, а не как установленный факт.",
        "limit": "Обсуждение не даёт полного набора правил для интерактивной партии.",
    },
    "S4": {
        "says": "Chidiroglou, Schädler и Schierup (2022) рассматривают архаические терракотовые игровые столы и Five Lines; реестр отмечает страницы 28–30.",
        "inference": "Археологическую форму доски можно сопоставлять с гипотезой, но само совпадение формы не называет игру.",
        "limit": "Большинство найденных досок нельзя уверенно приписать конкретной названной игре.",
    },
    "S5": {
        "says": "Ignatiadou (2019), страницы 144–146, обсуждает категории древних игр и отмечает неясность diagrammismos.",
        "inference": "Терминологическая неопределённость остаётся частью исследовательского вопроса.",
        "limit": "Обзор не восстанавливает недостающие ходы или критерий победы.",
    },
    "S6": {
        "says": "Costanza (2020) рассматривает последовательности и терминологию Pollux в нескольких книгах Onomasticon; реестр приводит статью целиком, без неподтверждённой узкой страницы.",
        "inference": "Работа задаёт контекст для чтения лексикографических loci Pollux и проверки их последовательности.",
        "limit": "Без сверки точной страницы нельзя приписывать статье отдельное узкое утверждение; она не является античной инструкцией к игре.",
    },
    "S7": {
        "says": "Austin (1940) — ранняя современная работа о греческих настольных играх; реестр указывает обсуждение на страницах 263–267.",
        "inference": "Её можно читать как часть историографии классификации и реконструкций.",
        "limit": "Современная классификация не заменяет первичное свидетельство и не устанавливает недостающие правила.",
    },
    "S8": {
        "says": "Lamer (1927) рассматривает lusoria tabula в энциклопедической статье; реестр отмечает приблизительный диапазон колонок и необходимость сверки со сканом.",
        "inference": "Запись полезна для истории более ранних терминологических различений.",
        "limit": "OCR неполон, а относящиеся к игре колонки требуют проверки по скану; не следует повторять идентификации без этой проверки.",
    },
    "S9": {
        "says": "Murray (1952) рассматривает историю настольных игр, кроме шахмат; реестр указывает страницы 24–34 и отмечает, что проверка конкретного издания ещё нужна.",
        "inference": "Работа представляет раннюю историографию реконструкций.",
        "limit": "Каталожная запись и скан не подтверждают точное утверждение без проверки нужных страниц.",
    },
    "S10": {
        "says": "Schädler (2002) рассматривает греческую игру City / Polis; реестр указывает страницы 91–102.",
        "inference": "Работу можно сопоставить с современной интерпретацией Polis, не превращая её в свидетельство античных правил.",
        "limit": "Реконструкция исследователя не доказывает тождество Polis, Cross-Lines и diagrammismos.",
    },
    "S11": {
        "says": "Crist, Browne и Soemers (2023) описывают Digital Ludeme Project и комбинирование археологических и вычислительных методов; реестр указывает статью 104005 и PDF-страницы 5–7 для метода.",
        "inference": "Это методологический прецедент для явного разделения свидетельств, реконструкции и вычислительного эксперимента.",
        "limit": "Методологическая статья не подтверждает правила рассматриваемой здесь древней игры.",
    },
    "S12": {
        "says": "Browne, Stephenson и Crist (2023) описывают базу Digital Ludeme Project; реестр указывает Open Research Europe, статью 164 и тематические разделы.",
        "inference": "Материал полезен для организации происхождения данных и раздельного хранения свидетельств, выводов и модельных компонентов.",
        "limit": "Структура базы и её метод не устанавливают историческую идентификацию этой игры.",
    },
    "S13": {
        "says": "Kurke (1999) рассматривает древние греческие настольные игры и их социальные/политические интерпретации; реестр указывает страницы 247–267, особенно 262–267.",
        "inference": "Работа входит в научную дискуссию об интерпретации игр и аналогий.",
        "limit": "Социальная аналогия не является прямым свидетельством конкретного хода, стартовой расстановки или победного условия.",
    },
    "S14": {
        "says": "Schädler (2009) рассматривает Pente Grammai / Five Lines и подчёркивает гипотетический характер предложенных правил.",
        "inference": "Реконструкцию Five Lines следует держать отдельно от Polis-like сеточной модели.",
        "limit": "В реестре расходятся номера страниц двух каталогов; требуется сверка по титульной пагинации сборника.",
    },
    "S15": {
        "says": "Paleothodoros (2022) рассматривает археологические игровые предметы из архаической Аттики; реестр указывает страницы 129–157.",
        "inference": "Археологические контексты помогают обсуждать материальные игровые предметы и изображения.",
        "limit": "Материальный контекст сам по себе не подтверждает, что конкретная доска принадлежит названной игре или раскрывает её правила.",
    },
}


def build_payload(csv_path=CSV_PATH, sources_path=SOURCES_PATH):
    with csv_path.open(newline="", encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    if not rows:
        raise ValueError(f"No simulation rows found in {csv_path}")

    seeds_by_mode = {}
    results = {}
    for mode in MODES:
        subset = [row for row in rows if row["mode"] == mode]
        if not subset:
            raise ValueError(f"No rows found for mode {mode}")
        seeds = [int(row["seed"]) for row in subset]
        if len(seeds) != len(set(seeds)):
            raise ValueError(f"Duplicate seeds found for mode {mode}")
        seeds_by_mode[mode] = set(seeds)
        reasons = {reason: sum(row["end_reason"] == reason for row in subset) for reason in REASONS}
        censored = sum(row["censored"].lower() == "true" for row in subset)
        terminal = reasons["no_pieces"] + reasons["no_legal_move"]
        if censored != reasons["turn_cap"] or terminal + censored != len(subset):
            raise ValueError(f"Terminal/censored rows are inconsistent for mode {mode}")
        results[mode] = {
            "n": len(subset),
            "reasons": reasons,
            "terminal": terminal,
            "censored": censored,
            "terminal_percent": round(100 * terminal / len(subset), 1),
            "median_turns": statistics.median(int(row["movement_turns"]) for row in subset),
            "mean_captures": round(
                statistics.mean(
                    int(row["white_captures"]) + int(row["black_captures"])
                    for row in subset
                ),
                3,
            ),
            "model_version": subset[0]["model_version"],
        }
    if seeds_by_mode[MODES[0]] != seeds_by_mode[MODES[1]]:
        raise ValueError("Movement modes do not use the same paired seed set")

    with sources_path.open(newline="", encoding="utf-8-sig") as file:
        sources = list(csv.DictReader(file))
    source_ids = [source["ID"] for source in sources]
    if len(source_ids) != len(set(source_ids)):
        raise ValueError("Duplicate source IDs found in source registry")
    missing_notes = set(source_ids) - EXHIBIT_NOTES.keys()
    if missing_notes:
        raise ValueError(f"Missing exhibit notes for sources: {', '.join(sorted(missing_notes))}")
    source_fields = (
        "ID",
        "Class",
        "Author / ancient source",
        "Title / locus",
        "Publication details",
        "Relevant pages / passage",
        "What to verify",
        "URL",
        "Status",
    )
    return {
        "csv": "research/simulation_v2_500x2.csv",
        "paired_seed_count": len(seeds_by_mode[MODES[0]]),
        "turn_cap": 3000,
        "results": results,
        "exhibit_notes": EXHIBIT_NOTES,
        "sources": [
            {field: source.get(field, "") for field in source_fields}
            for source in sources
        ],
    }


def render_js(payload):
    serialized = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    return f"window.DIAGRAMMA_SITE_DATA = {serialized};\n"


def main():
    payload = build_payload()
    OUTPUT_PATH.write_text(render_js(payload), encoding="utf-8")
    print(f"Wrote {OUTPUT_PATH.relative_to(HERE.parent)} from {CSV_PATH.name}")
    for mode, result in payload["results"].items():
        print(
            f"{mode}: {result['terminal']}/{result['n']} terminal, "
            f"{result['censored']} censored, median {result['median_turns']} turns, "
            f"mean captures {result['mean_captures']}"
        )


if __name__ == "__main__":
    main()
