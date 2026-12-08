import csv, json, statistics
from pathlib import Path
import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
BASE=Path(__file__).resolve().parents[1]
R=BASE/'research'; O=BASE/'output'; O.mkdir(exist_ok=True)
# Figure from the saved simulation CSV
rows=list(csv.DictReader(open(R/'simulation_500x2_cap3000.csv',encoding='utf-8-sig')))
labels=['Adjacent','Rook-like']
colors={'no_pieces':'#235A73','no_legal_move':'#D89B45','turn_cap':'#C65B4B'}
fig,ax=plt.subplots(figsize=(8,4.2))
left=[0,0]
for key,label in [('no_pieces','No pieces'),('no_legal_move','No legal move'),('turn_cap','Reached cap')]:
 vals=[sum(r['mode']==m and r['end_reason']==key for r in rows)/5 for m in ['adjacent','rook']]
 ax.barh(labels,vals,left=left,color=colors[key],label=label,height=.48)
 for i,v in enumerate(vals):
  if v>5: ax.text(left[i]+v/2,i,f'{v:.1f}%',ha='center',va='center',color='white',fontsize=9,fontweight='bold')
 left=[left[i]+vals[i] for i in range(2)]
ax.set_xlim(0,100);ax.set_xlabel('Share of 500 simulations (%)');ax.set_title('Termination under the toy model (3,000-move cap)')
ax.legend(ncol=3,loc='lower center',bbox_to_anchor=(.5,-.35),frameon=False)
ax.spines[['top','right','left']].set_visible(False);ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(R/'termination_plot.png',dpi=180,bbox_inches='tight');plt.close(fig)
# DOCX
D=Document(); sec=D.sections[0];sec.page_width=Inches(8.27);sec.page_height=Inches(11.69);sec.top_margin=Inches(.8);sec.bottom_margin=Inches(.8);sec.left_margin=Inches(.8);sec.right_margin=Inches(.8)
styles=D.styles
for sty in ['Normal','Title','Heading 1','Heading 2','Heading 3']:
 s=styles[sty];s.font.name='Times New Roman';s._element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman')
styles['Normal'].font.size=Pt(10.5);styles['Normal'].paragraph_format.space_after=Pt(5);styles['Normal'].paragraph_format.line_spacing=1.08
styles['Title'].font.size=Pt(20);styles['Title'].font.bold=True;styles['Title'].font.color.rgb=RGBColor(23,61,76)
styles['Heading 1'].font.size=Pt(15);styles['Heading 1'].font.color.rgb=RGBColor(23,61,76)
styles['Heading 2'].font.size=Pt(12);styles['Heading 2'].font.color.rgb=RGBColor(41,95,111)
# title
p=D.add_paragraph(style='Title');p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.add_run('OPERATION DIAGRAMMA')
p=D.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;r=p.add_run('Исследовательский каркас и журнал проверки');r.bold=True;r.font.size=Pt(14)
p=D.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.add_run('«От фрагментарных свидетельств до моделирования игровой механики: реконструкция диаграммизма»')
p=D.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;r=p.add_run('Рабочая версия от 8 декабря 2026 года. Это каркас, а не готовый авторский текст участников.');r.italic=True
D.add_heading('1. Исследовательский вопрос и текущая позиция',level=1)
D.add_paragraph('Исследовательский вопрос: какие элементы реконструкции игры, называемой diagrammismos / grammiai / Cross-Lines, можно вывести из античных и позднеантичных свидетельств, а какие остаются гипотезами? Как меняется поведение формализованной модели при изменении дальности хода?')
D.add_paragraph('Рабочий вывод: античные свидетельства дают отдельные сведения о названиях, 60 фишках двух цветов, сетчатом игровом поле и захвате фишки окружением в связанных описаниях, но не дают полного набора правил. Max Nelson (2020) предлагает, что Polis и Cross-Lines/Lines могут быть одной игрой или вариантами одного семейства. Поэтому проект моделирует не «доказанные правила diagrammismos», а явно обозначенный Polis-like сценарий и сравнивает его допущения.')
D.add_paragraph('ОБЯЗАТЕЛЬНОЕ АВТОРСКОЕ МЕСТО: [Участники самостоятельно формулируют, почему в центре работы именно diagrammismos и как они различают его с Polis, Pente grammai и Naumachia.]')
D.add_heading('2. Термины, которые нельзя склеивать без аргумента',level=1)
for t in [
('Diagrammismos / grammiai / Cross-Lines','Терминологически нестабильные названия. Pollux связывает diagrammismos с Polis; Photius определяет глагол как «играть на линиях». Это не полная инструкция к игре.'),
('Polis / poleis','«Город/города»: в источниках связано с сеткой и большим количеством разноцветных фишек; Nelson допускает совпадение или вариант Cross-Lines.'),
('Pente grammai / Five Lines','Обычно реконструируется как игра на пяти параллельных линиях, с пятью фишками у каждого и кубиком. Не равна 8×8 модели.'),
('Naumachia / Ship-Battle','Отдельное название; Nelson предлагает его возможную связь или вариантность с Five Lines, а не с Polis-like сеточной моделью.')]:
 p=D.add_paragraph();p.add_run(t[0]+'. ').bold=True;p.add_run(t[1])
D.add_heading('3. Что поддерживают источники, а что добавляет модель',level=1)
D.add_paragraph('Статусы: «засвидетельствовано» — прямое текстовое свидетельство; «выведено» — реконструкция из нескольких фрагментов; «гипотеза» — спорная научная интерпретация; «экспериментальное соглашение» — параметр, выбранный для симуляции, но не подтверждённый источником.')
data=[
('Состав','60 фишек двух цветов','Равное деление на 30 каждой стороны выводится из двух цветов/числа, но стартовая расстановка не описана.','30 + 30; случайное размещение'),
('Поле','Сетка или размеченные клетки в описании Polis/Cross-Lines','Размер, форма и число точек неизвестны.','8×8; центр 2×2 пуст'),
('Ход','Полного описания движения нет','Adjacent и rook-like дальность остаются вариантами.','Сравнение ближнего шага и любой свободной клетки по прямой'),
('Взятие','Захват окружением засвидетельствован для Polis-like описания','Перенос правила на все варианты Cross-Lines не гарантирован.','Сэндвич: враг между двумя своими'),
('Кости','Есть классификация среди игр случая/кубея; упоминаются кости','Неясно, использовались ли в каждой версии и как именно.','Только условный бросок для выбора первого игрока'),
('Победа','Полного правила нет','Устранение/блокировка — научное предположение; «большинство фишек» не засвидетельствовано.','Победа по числу фишек при остановке'),
('Агент','Античные игроки не случайные алгоритмы','Random policy — инструментальный baseline, не модель исторического поведения.','Случайный легальный ход')]
t=D.add_table(rows=1,cols=4);t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.style='Table Grid'
for c,txt in zip(t.rows[0].cells,['Элемент','Опора','Неопределённость','В пилоте']):c.text=txt
for row in data:
 cells=t.add_row().cells
 for c,txt in zip(cells,row):c.text=txt
for row in t.rows:
 for c in row.cells:
  c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
  for p in c.paragraphs:
   for run in p.runs:run.font.size=Pt(8.5)
for c in t.rows[0].cells:
 tcPr=c._tc.get_or_add_tcPr();shd=OxmlElement('w:shd');shd.set(qn('w:fill'),'173D4C');tcPr.append(shd)
 for r in c.paragraphs[0].runs:r.font.color.rgb=RGBColor(255,255,255);r.bold=True
D.add_paragraph('Подробная матрица с loci и следующими проверками дана в приложенном evidence_matrix.csv. Перед финальной сдачей участники должны сверить прямой текст каждого фрагмента с критическим изданием и зафиксировать, какое именно свидетельство используется для каждой механики.')
D.add_heading('4. Проверка реконструкции Max Nelson',level=1)
D.add_paragraph('Nelson (2020, Mouseion 17.1, pp. 3–42) пересматривает привычную схему из трёх игр. Он предлагает, что четыре именованных игры/термина могут сводиться к двум играм или вариантам двух игр: Ship-Battle/Five Lines и City-State/Polis, где Cross-Lines/Lines могли быть названием Polis или его варианта. Для сеточной игры он обсуждает 60 фишек, возможное использование костей и военные механики устранения или блокирования.')
D.add_paragraph('Оговорка: это научная реконструкция, а не консенсус о полном наборе правил. Stephen Kidd (2017) обсуждает неопределённость игры Polis и то, почему отдельные свидетельства могут лучше подходить к Five Lines. Dasen и Gavin (2022, pp. 280–282) прямо отмечают сопоставление диаграммизма с Cross-Lines и указывают на связь с Philemon, Photius и Pollux. Ignatiadou (2019, pp. 144–146) подчёркивает, что детали diagrammismos остаются неясными. В тексте следует сопоставить аргументы, не изображая простое большинство публикаций.')
D.add_paragraph('АВТОРСКОЕ МЕСТО: [Участники своими словами реконструируют аргумент Nelson: исходные свидетельства → промежуточный вывод → пределы вывода. Затем формулируют, что именно принимает/не принимает проект.]')
D.add_heading('5. Аудит вычислительного эксперимента',level=1)
D.add_paragraph('Исходные файлы: experiment.py и pilot_results.csv. Локально выполнены встроенные инвариантные проверки: корректность отдельных ходов, захват одного противника, отсутствие захвата своих, 30 фишек на сторону, пустой центр в тестовой раскладке и воспроизводимость seed. Эти проверки подтверждают отдельные свойства реализации, но не правильность исторической реконструкции.')
D.add_paragraph('Исходный пилот содержит 100 seed × 2 режима. При лимите 300 ходов 99 из 100 партий в каждом режиме достигли лимита; по одной партии завершилась отсутствием легального хода. Следовательно, исходная сводка сильно цензурирована: среднее число ходов почти равно лимиту, а победитель не определён в подавляющем большинстве партий.')
D.add_paragraph('Дополнительный воспроизводимый прогон: 500 парных seed на режим, лимит 3000 ходов. В режиме adjacent 336/500 партий завершились из-за потери всех фишек или отсутствия ходов, 164/500 достигли лимита. В режиме rook-like соответствующие числа — 430/500 и 70/500. Среднее число взятий на партию — 50.44 и 50.91. Первый игрок одинаково распределён между режимами (237 white, 263 black), поскольку одинаковые seed используются парно. Это описывает только текущую модель и случайную стратегию.')
D.add_picture(str(R/'termination_plot.png'),width=Inches(6.3))
p=D.paragraphs[-1];p.alignment=WD_ALIGN_PARAGRAPH.CENTER
cap=D.add_paragraph('Рис. 1. Доля завершений при моделируемых правилах; партии, достигшие лимита 3000 ходов, цензурированы.');cap.alignment=WD_ALIGN_PARAGRAPH.CENTER
D.add_paragraph('Что следует исправить до сильного эксперимента: сохранять цензурирование явно; выровнять первых игроков через попарные зеркальные прогоны; добавить стратегию захвата при наличии; вынести размер поля, стартовую схему, условие победы и кости в конфигурацию; повторять сценарии только после предварительной фиксации гипотез и метрик.')
D.add_paragraph('АВТОРСКОЕ МЕСТО: [Участники сами интерпретируют график и формулируют, что он позволяет сравнить. Обязательное ограничение: результат не доказывает, что античная партия завершалась быстрее или что один вариант исторически верен.]')
D.add_heading('6. Структура исследования: места самостоятельного текста',level=1)
for s in [
'Введение — [участники формулируют проблему, актуальность цифровой реконструкции и исследовательский вопрос].',
'Источниковая база — [самостоятельно объяснить временной разрыв между игрой и поздними словарями/комментариями; оценить передачу текста].',
'Историография — [сопоставить Nelson, Kidd, Ignatiadou, Dasen/Gavin и выбранные дополнительные работы].',
'Метод — [описать код, варианты параметров, random agent, seed, лимит и критерий цензурирования; указать роли участников].',
'Результаты — [вписать результаты только из сохранённых данных; не называть недоказанные правила фактами].',
'Обсуждение — [связать симуляции с аргументом, показать чувствительность результата к допущениям].',
'Заключение — [собственный короткий ответ на вопрос и пределы реконструкции].',
'Декларация использования ИИ — [участники пишут сами по фактически выполненным действиям; не копировать этот каркас как свою декларацию].']:
 D.add_paragraph(s,style='List Bullet')
D.add_heading('7. Приоритетные источники и loci',level=1)
D.add_paragraph('Ниже — ядро библиографии и реестр для самостоятельной проверки. Полный список и прямые ссылки находятся в source_registry.csv; там явно отмечены позиции, где нужно ещё закрепить страницу в выбранном издании. Источники не следует цитировать по пересказу в этой заготовке.')
refs=list(csv.DictReader(open(R/'source_registry.csv',encoding='utf-8-sig')))
t=D.add_table(rows=1,cols=4);t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.style='Table Grid'
for c,txt in zip(t.rows[0].cells,['ID','Источник / издание','Точный локатор','Проверка участником']):c.text=txt
for x in refs:
 cells=t.add_row().cells
 vals=[x['ID'],x['Author / ancient source']+' — '+x['Title / locus']+' ('+x['Publication details']+')',x['Relevant pages / passage'],x['What to verify']]
 for c,txt in zip(cells,vals):c.text=txt
for row in t.rows:
 for c in row.cells:
  c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.TOP
  for p in c.paragraphs:
   for r in p.runs:r.font.size=Pt(7.5)
for c in t.rows[0].cells:
 tcPr=c._tc.get_or_add_tcPr();shd=OxmlElement('w:shd');shd.set(qn('w:fill'),'173D4C');tcPr.append(shd)
 for r in c.paragraphs[0].runs:r.font.color.rgb=RGBColor(255,255,255);r.bold=True;r.font.size=Pt(8)
D.add_heading('8. Прозрачность и журнал работы',level=1)
D.add_paragraph('На 8 декабря: ассистент нашёл и материализовал в рабочую папку исходный Python-код и CSV пилота; прочитал код и структуру данных; выполнил встроенные assertions; проверил научные публикации и античные loci через издательские/научные страницы и полнотекстовые представления; сформировал реестр, матрицу и промпт Copilot; запустил дополнительную симуляцию 500×2 при cap=3000 и сохранил полный CSV, summary JSON и график. Участники пока не присылали авторский текст и не выполняли действий в Copilot в рамках этого журнала. Декларацию ИИ участники составляют сами.')
D.add_paragraph('Ошибки/исправления: первоначальная рамка проекта могла смешивать diagrammismos с Polis и Five Lines; исправлено на явное разведение терминов. Первичный пилот трактовался бы как «игры не заканчиваются»; исправлено: при cap 300 ходов данные цензурированы. В библиографическом реестре оставлена отметка о точечной проверке страницы для некоторых источников; непроверенные страницы не выдаются за окончательные.')
# footer/page
for sec in D.sections:
 p=sec.footer.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER
 p.add_run('OPERATION DIAGRAMMA · рабочий каркас · 8 декабря 2026').font.size=Pt(8)
D.save(O/'DIAGRAMMA_research_scaffold.docx')
print('created',O/'DIAGRAMMA_research_scaffold.docx','sources',len(refs),'figure',R/'termination_plot.png')
