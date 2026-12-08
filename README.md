# OPERATION DIAGRAMMA

Автономный музейный микроэкспонат и учебный исследовательский проект о реконструкции античных настольных игр по неполным свидетельствам.

## Открыть сайт

Откройте `index.html` в современном браузере. Сборка, сервер, внешние библиотеки и сетевые запросы не нужны.

Игровой режим — современная экспериментальная реконструкция, а не древняя инструкция. Seed интерактивной браузерной модели не совпадает с Python seed-for-seed; партии посетителя не входят в опубликованный CSV.

## Исследовательские материалы

- `experiment.py` — исходный baseline.
- `research/experiment_v2.py` — исследовательская модель Python v2.
- `research/simulation_v2_500x2.csv` — сохранённые результаты 500 парных seed для Adjacent и Rook.
- `research/evidence_matrix.csv` и `research/source_registry.csv` — матрица свидетельств и реестр источников.
- `research/README.md` — исследовательские заметки и методика.

## Проверки

```sh
node --test research/digital_lab_model.test.js
python3 -m unittest research.test_experiment_v2 research.test_site_data research.test_site_structure
```
