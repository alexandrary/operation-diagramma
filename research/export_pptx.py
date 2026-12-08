from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_THEME_COLOR
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'output' / 'DIAGRAMMA_defense.pptx'
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
C = {
 'navy': RGBColor(20, 45, 59), 'ink': RGBColor(25, 50, 64),
 'teal': RGBColor(37, 111, 121), 'teal2': RGBColor(220, 238, 235),
 'coral': RGBColor(199, 105, 74), 'coral2': RGBColor(248, 231, 220),
 'cream': RGBColor(246, 243, 235), 'white': RGBColor(255,255,255),
 'muted': RGBColor(99, 121, 130), 'line': RGBColor(219, 224, 222),
 'gold': RGBColor(225, 184, 104),
}
FONT='Aptos'

def shape(slide, kind, x,y,w,h, fill, line=None):
    s=slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb=fill
    s.line.fill.background() if line is None else None
    if line is not None: s.line.color.rgb=line
    return s

def text(slide, txt, x,y,w,h, size=18, color=None, bold=False, font=FONT, align=None, valign=MSO_ANCHOR.TOP, margin=0.02):
    box=slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf=box.text_frame; tf.clear(); tf.word_wrap=True
    tf.margin_left=Inches(margin); tf.margin_right=Inches(margin); tf.margin_top=Inches(margin); tf.margin_bottom=Inches(margin); tf.vertical_anchor=valign
    for i,line in enumerate(txt.split('\n')):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        p.text=line; p.font.name=font; p.font.size=Pt(size); p.font.bold=bold; p.font.color.rgb=color or C['ink']
        if align is not None: p.alignment=align
        p.space_after=Pt(5)
    return box

def base(title, n, sub=None, dark=False):
    s=prs.slides.add_slide(BLANK)
    bg=C['navy'] if dark else C['cream']
    s.background.fill.solid(); s.background.fill.fore_color.rgb=bg
    if dark:
        text(s,'OPERATION DIAGRAMMA',.72,.38,4,.28,10,C['teal2'],True)
        color=C['white']; muted=C['teal2']
    else:
        color=C['ink']; muted=C['muted']
    if '\n' in title:
        text(s,title,.75,.68,11.9,1.08,30,color,True)
        if sub: text(s,sub,.78,1.95,11.8,.54,13,muted)
    else:
        text(s,title,.75,.68,11.9,.8,27,color,True)
        if sub: text(s,sub,.78,1.52,11.8,.47,13,muted)
    if not dark:
        shape(s,MSO_SHAPE.RECTANGLE,.75,7.13,11.85,.012,C['line'])
        text(s,'OPERATION DIAGRAMMA',.76,7.18,4,.18,8,C['muted'])
        text(s,f'{n:02d}',12.05,7.16,.5,.2,9,C['teal'],True,align=PP_ALIGN.RIGHT)
    return s

def card(slide,x,y,w,h,heading,body,accent=None,fill=None, hsize=16,bsize=13):
    shape(slide,MSO_SHAPE.ROUNDED_RECTANGLE,x,y,w,h,fill or C['white'])
    if accent: shape(slide,MSO_SHAPE.RECTANGLE,x,y,.07,h,accent)
    text(slide,heading,x+.22,y+.18,w-.42,.46,hsize,C['ink'],True)
    text(slide,body,x+.22,y+.72,w-.42,h-.82,bsize,C['muted'])

def notes(slide, content):
    slide.notes_slide.notes_text_frame.text=content

# 1 cover
s=base('От фрагментов\nк правилам игры',1,'Реконструкция diagrammismos и проверка гипотез через симуляцию',True)
text(s,'Университетский проект по цифровой грамотности\nИсторический факультет НИУ ВШЭ · защита 12 декабря 2026',.82,5.58,7.1,.7,14,C['teal2'])
# schematic board graphic
for i in range(7):
    shape(s,MSO_SHAPE.RECTANGLE,8.35+i*.47,1.55,.012,3.55,C['teal'])
    shape(s,MSO_SHAPE.RECTANGLE,8.35,1.55+i*.47,3.0,.012,C['teal'])
for x,y,c in [(8.58,1.78,'coral'),(9.52,2.25,'teal2'),(10.47,2.72,'coral'),(9.05,3.19,'teal2'),(10.0,3.66,'coral'),(10.95,4.13,'teal2')]:
    shape(s,MSO_SHAPE.OVAL,x,y,.26,.26,C[c])
shape(s,MSO_SHAPE.OVAL,11.3,1.4,.58,.58,C['gold'])
text(s,'Обложечная схема условна; она не изображает археологическую находку.',8.28,5.48,4.1,.45,9,C['teal2'])
notes(s,'Визуальная концепция условная и схематическая, не документальная реконструкция. Основной вопрос: что из механики игры можно вывести из фрагментарных свидетельств, а что добавляет модель?')

# 2 terminology
s=base('Сначала нужно понять, какую игру мы реконструируем',2,'Античные названия не образуют прозрачную инструкцию.')
card(s,.78,2.18,3.78,1.45,'Polis / poleis','«Город / города»: сетчатое поле и много фишек описаны в связанных источниках.',C['teal'])
card(s,4.77,2.18,3.78,1.45,'Diagrammismos / grammiai','Pollux связывает термин с Polis; Photius объясняет игру «на линиях».',C['coral'])
card(s,8.76,2.18,3.78,1.45,'Pente grammai','Отдельная традиция: пять параллельных линий, пять фишек на игрока, кости.',C['gold'])
shape(s,MSO_SHAPE.ROUNDED_RECTANGLE,.78,4.05,11.76,1.55,C['navy'])
text(s,'Проверяемая развилка',1.05,4.3,2.6,.3,12,C['gold'],True)
text(s,'Cross-Lines — отдельная неизвестная игра? Или название / вариант игры Polis?',3.82,4.23,8.15,.62,17,C['white'],True)
text(s,'Не смешивать с гипотезой Nelson о связи Naumachia и Five Lines.',1.05,5.13,10.8,.3,12,C['teal2'])
notes(s,'Pollux, Onomasticon 9.97–99; Photius, Lexicon δ 301; Hesychius, s.v. δ 978; Nelson 2020, pp. 3–9; Schädler 2009, pp. 173–196 in accessible proceedings text (pagination to reconcile). Терминологическая развилка остаётся открытой.')

# 3 attested vs missing
s=base('Что действительно засвидетельствовано?',3,'Свидетельства дают фрагменты механики, но не полный свод правил.')
items=[('60 фишек двух цветов','Свидетельство поздней античной традиции о Cross-Lines и связанных играх.',C['teal']),('Сетчатые клетки','Для Polis описано поле с размеченными клетками; точный размер сетки неизвестен.',C['coral']),('Захват окружением','Pollux описывает снятие чужой фишки, зажатой двумя своими, для Polis-like игры.',C['gold']),('Кости — не решённый вопрос','Игры встречаются в классификациях игр случая; применение в каждой версии неясно.',C['teal'])]
for i,(h,b,a) in enumerate(items): card(s,.78+(i%2)*5.97,2.16+(i//2)*1.58,5.74,1.35,h,b,a,hsize=15,bsize=12)
shape(s,MSO_SHAPE.ROUNDED_RECTANGLE,.78,5.48,11.76,.75,C['coral2'])
text(s,'Не засвидетельствованы: поле 8×8 · стартовая расстановка · дальность хода · условие победы',1.0,5.71,11.25,.27,14,C['coral'],True)
notes(s,'Suetonius, Ludus fr. 1.16–17 Taillardat, preserved by Eustathius; Pollux, Onomasticon 9.98–99 and 7.206; Nelson 2020, pp. 5–7; Dasen & Gavin 2022, pp. 280–282. Transfer of the capture rule from Polis to every Cross-Lines variant is an interpretation.')

# 4 Nelson
s=base('Нельсон предлагает пересобрать классификацию',4,'Это аргументированная гипотеза, а не найденный древний свод правил.')
card(s,.78,2.2,5.25,2.8,'Прежняя схема','Polis / Poleis\nCross-Lines / Lines\nFive Lines\nNaumachia\n\nCross-Lines оставался слабо понят.',C['muted'],C['white'],16,16)
shape(s,MSO_SHAPE.CHEVRON,6.27,3.1,.62,.75,C['coral'])
card(s,7.12,2.2,5.42,2.8,'Nelson (2020)','Две игры или семейства вариантов\n\nNaumachia может соотноситься с Five Lines\n\nCross-Lines / Lines может быть названием Polis',C['teal'],C['white'],16,14)
text(s,'Альтернативы: Schädler (2009), Kidd (2017), Ignatiadou (2019), Dasen & Gavin (2022).',.95,5.46,11.5,.4,12,C['muted'])
text(s,'Имена, доски и правила могли меняться по времени и месту.',.95,6.13,11.5,.35,15,C['ink'],True)
notes(s,'Nelson 2020, Mouseion 17.1, pp. 3–42 (especially pp. 3–9, 23–37). Alternatives/context: Schädler 2009; Kidd 2017, pp. 83–99; Ignatiadou 2019, pp. 144–146; Dasen & Gavin 2022, pp. 280–282. Do not present Nelson\'s classification as consensus.')

# 5 evidence to model
s=base('Как текст превратился в модель',5,'Каждый переход от свидетельства к коду помечаем по степени уверенности.')
levels=[('ЗАСВИДЕТЕЛЬСТВОВАНО','60 фишек · два цвета',C['teal'],2.32),('ВЫВОД','Сетка и захват окружением для Polis-like модели',C['teal'],3.3),('ГИПОТЕЗА','Adjacent или rook-like ход · сравниваемые правила',C['gold'],4.28),('ЭКСПЕРИМЕНТАЛЬНОЕ СОГЛАШЕНИЕ','8×8 · пустой центр · случайный агент · предел ходов',C['coral'],5.26)]
for i,(h,b,a,y) in enumerate(levels):
    shape(s,MSO_SHAPE.ROUNDED_RECTANGLE,.9,y-0.34,11.5,.72,C['white'])
    shape(s,MSO_SHAPE.RECTANGLE,.9,y-.34,.11,.72,a)
    text(s,h,1.18,y-.22,2.7,.25,11,a,True)
    text(s,b,4.0,y-.26,7.9,.46,15,C['ink'],i==3)
text(s,'Модельные соглашения — не исторические факты.',.95,6.35,11.4,.34,15,C['coral'],True)
notes(s,'Model parameters are documented in experiment.py and research/experiment_v2.py. Historical backing and uncertainty are listed in evidence_matrix.csv and source_registry.csv. Board 8x8, 30+30 placement, central 2x2 opening, random agent, turn cap, and majority adjudication in baseline are not attested. Version 2 records terminal state and censoring without assigning a historical winner.')

# 6 experiment
s=base('Что сравнивает вычислительный эксперимент',6,'Параметры фиксированы; меняется дальность ортогонального хода.')
params=[('01','8×8','Размер поля выбран авторами модели'),('02','30 + 30','Две стороны; начальная расстановка случайна'),('03','Adjacent / rook','Соседняя клетка или любая свободная по прямой'),('04','500 seed','Те же seed в паре сравниваемых режимов'),('05','3 000 ходов','Достигшие лимита партии считаются цензурированными')]
for i,(n,h,b) in enumerate(params):
    x=.78+i*2.39
    shape(s,MSO_SHAPE.ROUNDED_RECTANGLE,x,2.35,2.2,2.28,C['white'])
    text(s,n,x+.18,2.58,.5,.3,12,C['coral'],True)
    text(s,h,x+.18,3.04,1.9,.46,17,C['ink'],True)
    text(s,b,x+.18,3.67,1.86,.75,11,C['muted'])
shape(s,MSO_SHAPE.ROUNDED_RECTANGLE,.78,5.05,11.75,.86,C['teal2'])
text(s,'Проверки кода',1.02,5.31,1.8,.28,13,C['teal'],True)
text(s,'границы хода · захват · число фишек · повторяемость seed',3.08,5.28,8.8,.3,14,C['ink'])
notes(s,'The source script\'s built-in assertions passed. Version 2 additionally records censored=true for runs reaching the cap and leaves historical winner undetermined. This is a fixed random-agent scenario, not a reconstruction that can be validated by matching a known outcome. Files: research/experiment_v2.py, simulation_v2_500x2.csv, summary JSON.')

# 7 chart
s=base('Rook-вариант чаще заканчивает партии в этой модели',7,'500 seed на режим · предел 3 000 ходов · случайный выбор хода.')
chart_x=3.12; chart_w=8.5; bar_h=.56
for idx,(label,term,cens) in enumerate([('Adjacent',67.2,32.8),('Rook-like',86.0,14.0)]):
    y=2.55+idx*1.35
    text(s,label,.86,y+.11,1.9,.32,16,C['ink'],True)
    w1=chart_w*term/100; w2=chart_w*cens/100
    shape(s,MSO_SHAPE.RECTANGLE,chart_x,y,w1,bar_h,C['teal'])
    shape(s,MSO_SHAPE.RECTANGLE,chart_x+w1,y,w2,bar_h,C['coral'])
    text(s,f'{term:.1f}%',chart_x+w1/2-.55,y+.15,1.1,.25,13,C['white'],True,align=PP_ALIGN.CENTER)
    text(s,f'{cens:.1f}%',chart_x+w1+w2/2-.5,y+.15,1.0,.25,13,C['white'],True,align=PP_ALIGN.CENTER)
shape(s,MSO_SHAPE.RECTANGLE,3.15,5.1,.18,.18,C['teal']); text(s,'Завершилась по терминальному условию*',3.45,5.08,3.45,.3,11,C['muted'])
shape(s,MSO_SHAPE.RECTANGLE,7.43,5.1,.18,.18,C['coral']); text(s,'Цензурирована: достигла лимита',7.72,5.08,3.5,.3,11,C['muted'])
text(s,'Медиана ходов: 2 162 vs 1 499,5     ·     Среднее взятий: 50,44 vs 50,91',.98,5.7,11.5,.37,15,C['ink'],True)
text(s,'* Устранение фишек или отсутствие легального хода; это не доказывает историческое условие победы.',.98,6.25,11.6,.33,10,C['muted'])
notes(s,'Data: research/simulation_v2_500x2.csv and summary. Adjacent terminal reasons: no_pieces=327, no_legal_move=9, turn_cap=164. Rook: no_pieces=413, no_legal_move=17, turn_cap=70. Thus 67.2% vs 86.0% reached a modeled terminal condition. Medians 2162.0 vs 1499.5; mean total captures 50.436 vs 50.906. The engine is random legal-move selection; game rules and outcome adjudication are experimental. Do not frame this as evidence that ancient games ended this way.')

# 8 limits
s=base('Результат показывает чувствительность к допущению',8,'Он не выбирает исторически верную реконструкцию.')
limits=[('Агент','Случайный ход не воспроизводит человеческую стратегию.',C['teal']),('Победа','Условие победы не сохранилось; терминальное состояние ≠ историческая победа.',C['coral']),('Поле и старт','8×8 и расположение фишек не засвидетельствованы.',C['gold']),('Кости','В этой модели влияют только на выбор первого игрока.',C['teal']),('Цензурирование','164 и 70 партий из 500 дошли до лимита 3 000 ходов.',C['coral'])]
for i,(h,b,a) in enumerate(limits):
    x=.8+(i%3)*4.0; y=2.18+(i//3)*1.68
    card(s,x,y,3.75,1.4,h,b,a,hsize=15,bsize=12)
text(s,'Следующий честный шаг: менять по одному допущению и сохранять пары seed.',.92,5.85,11.5,.45,16,C['ink'],True)
notes(s,'Source: model code and simulation CSV/summary. Methodological precedent: Crist, Browne & Soemers 2023, JAS: Reports 49, 104005; Browne, Stephenson & Crist 2023, Open Research Europe 3, 164. Digital play-outs explore consequences of explicit rule sets; they do not prove which historical rule set was played.')

# 9 author slide
s=base('Авторский вывод проекта',9,'Этот слайд должна заполнить команда по собственным результатам и аргументам.')
shape(s,MSO_SHAPE.RECTANGLE,.76,2.08,.12,3.62,C['coral'])
shape(s,MSO_SHAPE.ROUNDED_RECTANGLE,.88,2.08,11.64,3.62,C['white'])
text(s,'[ВСТАВИТЬ САМОСТОЯТЕЛЬНО НАПИСАННЫЙ ТЕЗИС]',1.18,2.55,10.7,.62,22,C['ink'],True)
text(s,'1. Какое название игры использует проект и почему?\n2. Какие правила прямо подтверждены источниками?\n3. Что показала симуляция — и какой вывод она не позволяет сделать?',1.2,3.55,10.6,1.45,16,C['muted'])
text(s,'Не выдавать этот шаблон за авторский вывод. Не писать декларацию ИИ по чужому тексту.',1.1,6.12,11.2,.36,12,C['coral'],True)
notes(s,'PLACEHOLDER: team must replace this with its own independently written conclusion after agreeing on terminology and interpreting the model results. Do not invent participant contributions. Prepare authors\' own AI-use declaration based on what they actually did.')

# 10 close
s=base('Тезис для авторской проверки',10,'Вопрос для защиты: какие независимые находки или тексты позволили бы различить соседний и дальний ход?',True)
text(s,'Симуляция проверяет\nследствия гипотезы.',.92,2.45,7.8,1.2,30,C['white'],True)
text(s,'Она не устанавливает,\nкакими были античные правила.',.95,4.12,8.9,1.0,22,C['teal2'])
# small rule line
shape(s,MSO_SHAPE.RECTANGLE,.95,5.55,2.35,.055,C['coral'])
text(s,'Ключевые источники: Pollux 9.97–99 · Nelson 2020 · Kidd 2017\nDasen & Gavin 2022 · Ignatiadou 2019',.95,5.87,8.8,.55,11,C['teal2'])
notes(s,'The closing statement is a proposed analytical framing, not a participant-authored conclusion. Sources: Nelson, Mouseion 17.1 (2020), 3–42; Kidd, BGSJ 11 (2017), 83–99; Dasen & Gavin, BGSJ 16.1 (2022), 251–307; Ignatiadou, Archimède 6 (2019), 144–159; Pollux, Onomasticon IX.97–99.')

prs.save(OUT)
print(OUT)
