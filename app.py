import streamlit as st
from streamlit.components.v1 import html as _components_html
from pathlib import Path
import base64

# ---------- НАСТРОЙКА ----------
st.set_page_config(
    page_title="Правильное питание",
    page_icon="🥗",
    layout="centered",
    initial_sidebar_state="expanded",
    # Меню приложения: лишние ссылки прячем, диалог «About» — на русском
    menu_items={
        "Get help": None,
        "Report a bug": None,
        "About": "# Правильное питание\n\n"
                 "Интерактивная книжка о том, что, как и зачем мы едим. "
                 "Материал носит познавательный характер и не заменяет консультацию врача.",
    },
)

IMG_DIR = Path("images")

# ---------- КАРТИНКИ ----------
# Если рядом с этим файлом лежит папка images/ и в ней есть файл с нужным именем
# (например, images/cover.jpg) — показывается ваша фотография.
# Если файла нет — вместо него рисуется красивая «иллюстрация» из эмодзи,
# поэтому приложение выглядит аккуратно и без единой картинки.
MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
        ".webp": "image/webp", ".gif": "image/gif"}

GRADIENTS = [
    "linear-gradient(135deg, #e8f5df 0%, #fdf6dc 100%)",
    "linear-gradient(135deg, #fdf0dc 0%, #f9dfd2 100%)",
    "linear-gradient(135deg, #e3f2ee 0%, #e8f5df 100%)",
    "linear-gradient(135deg, #fbeaf0 0%, #fdf6dc 100%)",
    "linear-gradient(135deg, #eaf1fb 0%, #e3f2ee 100%)",
]

# ---------- ПЕРЕХВАТ ССЫЛОК ----------
if "page" not in st.session_state:
    st.session_state.page = 0
if "bookmarks" not in st.session_state:
    st.session_state.bookmarks = set()
if "nav_key" not in st.session_state:
    st.session_state.nav_key = 0

if "page" in st.query_params:
    try:
        target_page = int(st.query_params["page"])
        if target_page != st.session_state.page:
            st.session_state.page = max(0, target_page)
            st.session_state.nav_key += 1
            st.query_params.clear()
            st.rerun()
    except ValueError:
        pass

# ---------- СТИЛИ ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=PT+Serif:ital,wght@0,400;0,700;1,400&family=PT+Sans:wght@400;700&display=swap');

/* ВНЕШНИЙ ФОН (вокруг книги) — КРЕМОВЫЙ */
.stApp {
    background-color: #f4f1ea !important;
}

/* ЛИСТ КНИГИ — БЕЛЫЙ (растягиваем на весь экран) */
.block-container {
    max-width: 820px !important;
    background-color: #ffffff !important;

    padding-top: 2.5rem !important;
    padding-bottom: 4rem !important;
    padding-left: 3rem !important;
    padding-right: 3rem !important;

    /* Рамка и тень для эффекта книги */
    border-left: 1px solid #e2d9c8;
    border-right: 1px solid #e2d9c8;
    box-shadow: 0 0 30px rgba(80, 60, 30, .15);

    /* Блок всегда растягивается на весь экран по высоте */
    height: auto !important;
    min-height: calc(100vh - 2rem) !important;
    margin-bottom: 2rem !important;

    /* ФИКС: без этого flex сжимает белый лист до высоты одного экрана */
    flex-shrink: 0 !important;
}

/* На телефонах поля поменьше */
@media (max-width: 640px) {
    .block-container {
        padding-left: 1.1rem !important;
        padding-right: 1.1rem !important;
    }
}

/* Базовый текст */
.book-content {
    font-family: 'PT Serif', Georgia, 'Times New Roman', serif;
    color: #1f1b16;
}

/* Заголовки содержания */
.toc-title {
    font-family: 'PT Serif', Georgia, serif;
    font-size: 1.8rem; color: #2e5e2a; text-align: center;
    margin: 0 0 .3rem 0;
}
.toc-sub {
    text-align: center; color: #9a8f7d;
    font-family: 'PT Sans', Arial, sans-serif;
    font-size: .9rem; margin-bottom: 2rem;
}

/* СОДЕРЖАНИЕ */
.toc-list { list-style: none; padding: 0; margin: 0; }
.toc-list li { margin-bottom: 0.8rem; }
.toc-list a {
    display: flex;
    align-items: baseline;
    text-decoration: none !important;
    color: #1f1b16 !important;
    font-family: 'PT Serif', Georgia, serif;
    font-size: 1.15rem;
    padding: 0.4rem 0.6rem;
    border-radius: 4px;
    transition: background 0.2s, color 0.2s;
}
.toc-list a:hover { background-color: #eef6e8; color: #2e7d32 !important; }
.toc-num { color: #9a8f7d; font-family: 'PT Sans', Arial, sans-serif; font-weight: 700; margin-right: 1rem; min-width: 1.5rem; }
.toc-title-text { flex-shrink: 0; }
.toc-dots { flex-grow: 1; border-bottom: 2px dotted #9a8f7d; margin: 0 1rem; position: relative; top: -0.25rem; }
.toc-page { color: #9a8f7d; font-family: 'PT Sans', Arial, sans-serif; font-weight: 700; }

/* Убираем подчеркивание у заголовков */
h1, h2, h3, h4, h5, h6 { text-decoration: none !important; }

/* Убираем подсказку "Press Enter to apply" в поле номера страницы */
[data-testid="InputInstructions"] { display: none !important; }

/* Индикатор страницы под нижней навигацией */
.page-indicator { text-align: center; color: #9a8f7d; font-family: 'PT Sans', Arial, sans-serif; }

/* Прячем кнопку "Deploy" и подвал "Made with Streamlit" */
[data-testid="stAppDeployButton"],
[data-testid="stDeployButton"],
[data-testid="stFooter"],
.stFooter,
footer { display: none !important; }

/* ===== АДАПТАЦИЯ ПОД ТЁМНУЮ ТЕМУ =====
   Скрипт ниже следит за темой Streamlit и вешает класс book-dark на <body>. */
body.book-dark .stApp { background-color: #131210 !important; }
body.book-dark .block-container {
    background-color: #1c1a17 !important;
    border-left: 1px solid #34302a !important;
    border-right: 1px solid #34302a !important;
    box-shadow: 0 0 30px rgba(0, 0, 0, .55) !important;
}
body.book-dark .book-content { color: #ece7de !important; }
body.book-dark .book-content h2 { color: #a9d79a !important; }
body.book-dark h3 { color: #a9d79a !important; }
body.book-dark div[style*="#9a8f7d"] { color: #a89e8d !important; }
body.book-dark .toc-title { color: #a9d79a !important; }
body.book-dark .toc-sub { color: #a89e8d !important; }
body.book-dark .toc-list a { color: #ece7de !important; }
body.book-dark .toc-list a:hover { background-color: #232b20; color: #a9d79a !important; }
body.book-dark .toc-num, body.book-dark .toc-page { color: #a89e8d !important; }
body.book-dark .toc-dots { border-bottom-color: #565045; }
body.book-dark .fig-caption,
body.book-dark div[style*="#6d6457"] { color: #b3a995 !important; }
body.book-dark div[style*="#eef6e8"] { background-color: #1f2a1d !important; color: #e1ead9 !important; }
body.book-dark .page-indicator { color: #a89e8d !important; }
body.book-dark .book-figure img { border-color: #34302a !important; }
body.book-dark .illus { filter: brightness(.82) saturate(.9); }
</style>
""", unsafe_allow_html=True)


# ---------- КАРТИНКИ: ФУНКЦИИ ----------
def _b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode()


def show_image(filename: str, caption: str = "", width: str = "100%",
               emoji=None, big: bool = True):
    """Показывает файл из images/, а если его нет — иллюстрацию из эмодзи."""
    caption_html = (
        f'<div class="fig-caption" style="font-family: PT Sans, Arial, sans-serif; '
        f'font-size: .88rem; color: #6d6457; margin-top: .55rem; font-style: italic;">'
        f'Рис. {caption}</div>'
    ) if caption else ""

    path = IMG_DIR / filename
    if path.exists():
        mime = MIME.get(path.suffix.lower(), "image/jpeg")
        st.markdown(
            f'<div class="book-figure" style="margin: 1.2rem 0; text-align: center;">'
            f'<img src="data:{mime};base64,{_b64(path)}" alt="{caption}" '
            f'style="max-width: {width}; border-radius: 4px; border: 1px solid #e2d9c8; '
            f'box-shadow: 0 3px 10px rgba(80,60,30,.08);">'
            f'{caption_html}</div>',
            unsafe_allow_html=True)
        return

    if not emoji:
        return  # нет ни файла, ни эмодзи — ничего не рисуем

    grad = GRADIENTS[sum(map(ord, filename)) % len(GRADIENTS)]
    size = "3.4rem" if big else "2.5rem"
    pad = "2.2rem 1rem" if big else "1.4rem 1rem"
    spans = "".join(f"<span>{e}</span>" for e in emoji)
    st.markdown(
        f'<div class="book-figure" style="margin: 1.2rem 0; text-align: center;">'
        f'<div class="illus" style="max-width: {width}; margin: 0 auto; background: {grad}; '
        f'border: 1px solid #e2d9c8; border-radius: 6px; padding: {pad}; '
        f'box-shadow: 0 3px 10px rgba(80,60,30,.08); display: flex; flex-wrap: wrap; '
        f'justify-content: center; gap: .9rem; font-size: {size}; line-height: 1.2;">'
        f'{spans}</div>{caption_html}</div>',
        unsafe_allow_html=True)


# ---------- ВСПОМОГАТЕЛЬНЫЕ БЛОКИ ТЕКСТА ----------
P_STYLE = "font-size:1.08rem; line-height:1.75; text-align:justify; text-indent:1.6em; margin:0 0 .85rem 0;"


def P(text: str) -> str:
    """Абзац в стиле книги."""
    return f'<p style="{P_STYLE}">{text}</p>'


def FACT(text: str, label: str = "Знаете ли вы?") -> str:
    """Выделенная врезка."""
    return (
        '<div style="background: #eef6e8; border-left: 4px solid #4c8c3a; padding: .9rem 1.1rem; '
        'margin: 1.4rem 0; font-size: 1rem; line-height: 1.65; color: #2f3a2b;">'
        f'<b>{label}</b> {text}</div>'
    )


# Наглядная «тарелка» (круговая диаграмма из чистого CSS)
def _dot(color: str) -> str:
    return (f'<span style="display:inline-block; width:14px; height:14px; border-radius:3px; '
            f'background:{color}; margin-right:.55rem; vertical-align:-1px;"></span>')


PLATE_HTML = (
    '<div style="display:flex; gap:1.8rem; align-items:center; justify-content:center; '
    'flex-wrap:wrap; margin:1.4rem 0;">'
    '<div style="width:190px; height:190px; border-radius:50%; '
    'background:conic-gradient(#e0b13a 0 25%, #d9674b 25% 50%, #6aa84f 50% 100%); '
    'border:6px solid #ffffff; box-shadow:0 3px 12px rgba(0,0,0,.2);"></div>'
    '<div style="font-family: PT Sans, Arial, sans-serif; font-size:1rem; line-height:2;">'
    f'<div>{_dot("#6aa84f")}<b>½</b> — овощи и фрукты</div>'
    f'<div>{_dot("#e0b13a")}<b>¼</b> — цельные злаки</div>'
    f'<div>{_dot("#d9674b")}<b>¼</b> — белок</div>'
    '<div style="color:#9a8f7d; font-size:.88rem;">+ немного растительного масла и вода</div>'
    '</div></div>'
)

# ---------- КОНТЕНТ ----------
PAGES = [
    {"title": "Обложка", "is_cover": True},
    {"title": "Содержание", "is_toc": True},

    # ---------- Глава 1 ----------
    {
        "title": "Что такое правильное питание",
        "image": "intro.jpg",
        "emoji": ["🥗", "🍎", "🥦", "🍞"],
        "caption": "Правильное питание — это про баланс, а не про запреты",
        "width": "80%",
        "lead": "Правильное питание — это не диета и не список запретов. Это привычка есть так, "
                "чтобы организм получал всю необходимую энергию и питательные вещества — "
                "в нужном количестве и в нужной пропорции.",
        "blocks": [
            {
                "type": "heading", "text": "Баланс, разнообразие, умеренность",
                "image": "principles.jpg", "emoji": ["⚖️", "🌈", "🥄"],
                "caption": "Три принципа здорового рациона", "width": "55%",
                "text_body": P(
                    "<i>Баланс</i> означает, что энергия, которую мы получаем с едой, примерно соответствует "
                    "той, что тратит организм, а белки, жиры и углеводы поступают в разумных пропорциях. "
                    "<i>Разнообразие</i> — потому что не существует «суперпродукта», который даёт всё сразу: "
                    "чем пестрее рацион, тем больше шансов получить все нужные вещества. "
                    "<i>Умеренность</i> — любой продукт в большом количестве перестаёт быть полезным."
                )
            },
            {
                "type": "heading", "text": "Зачем это нужно",
                "text_body": P(
                    "Питание влияет на энергию, настроение, сон, иммунитет и физическую форму. "
                    "По данным Всемирной организации здравоохранения (ВОЗ), здоровый рацион защищает "
                    "от недоедания во всех его формах, а также от неинфекционных заболеваний — "
                    "диабета, болезней сердца, инсульта и некоторых видов рака."
                )
            },
            {
                "type": "heading", "text": "Не диета, а образ жизни",
                "text_body": P(
                    "Диета обычно временна: её начинают «с понедельника» и заканчивают, когда терпение иссякает. "
                    "Правильное питание строится иначе — это гибкая система привычек, которую можно "
                    "сохранять годами, не чувствуя себя на «диете»."
                ) + FACT(
                    "Слово «диета» происходит от греческого <i>díaita</i> — «образ жизни». "
                    "Изначально оно вовсе не означало ограничения в еде."
                )
            },
        ]
    },

    # ---------- Глава 2 ----------
    {
        "title": "Белки, жиры и углеводы: топливо и строительный материал",
        "image": "macros.jpg",
        "emoji": ["🍗", "🥑", "🍚", "🥚"],
        "caption": "Макронутриенты — основа любого рациона",
        "width": "80%",
        "lead": "Белки, жиры и углеводы называют макронутриентами: их нужно много (в граммах), "
                "и именно они дают организму энергию. У каждого своя роль, и ни один не «лишний».",
        "blocks": [
            {
                "type": "heading", "text": "Белки",
                "image": "protein.jpg", "emoji": ["🥚", "🐟", "🫘", "🧀"],
                "caption": "Источники белка", "width": "60%",
                "text_body": P(
                    "Из белков строятся мышцы, ферменты, гормоны и клетки иммунной системы. "
                    "Источники — рыба, птица, яйца, молочные продукты, бобовые, орехи. "
                    "Для здорового взрослого с невысокой нагрузкой ориентир — около 0,8 г белка "
                    "на килограмм массы тела в сутки; спортсменам, пожилым людям и беременным "
                    "может требоваться больше. Энергетическая ценность: 4 ккал на грамм."
                )
            },
            {
                "type": "heading", "text": "Жиры",
                "image": "fats.jpg", "emoji": ["🥑", "🫒", "🌰", "🐟"],
                "caption": "Полезные жиры: авокадо, оливки, орехи, жирная рыба", "width": "60%",
                "text_body": P(
                    "Жиры нужны для усвоения витаминов A, D, E и K, для построения клеточных мембран и гормонов. "
                    "Важно качество: полезны ненасыщенные жиры — оливковое и другие растительные масла, орехи, "
                    "авокадо, жирная рыба (источник омега-3). Насыщенных жиров (жирное мясо, сливочное масло, "
                    "колбасы) стоит есть меньше, а транс-жиров, которые встречаются в части кондитерских "
                    "изделий и фастфуда, — как можно меньше. Энергетическая ценность жиров — 9 ккал на грамм, "
                    "то есть более чем вдвое выше, чем у белков и углеводов."
                )
            },
            {
                "type": "heading", "text": "Углеводы",
                "image": "carbs.jpg", "emoji": ["🌾", "🥔", "🍞", "🍬"],
                "caption": "Сложные и простые углеводы", "width": "60%",
                "text_body": P(
                    "Углеводы — главный источник энергии для мозга и мышц. «Сложные» углеводы (цельные злаки, "
                    "овощи, бобовые) перевариваются медленно и содержат клетчатку. «Простые» (сахар, сладости, "
                    "белая выпечка, сладкие напитки) быстро повышают уровень глюкозы в крови, а насыщения "
                    "дают мало. ВОЗ советует получать не менее 25 г клетчатки в день."
                ) + FACT(
                    "Клетчатка не переваривается нашими ферментами, но служит пищей для полезных бактерий "
                    "кишечника — поэтому её называют «топливом для микробиоты»."
                )
            },
        ]
    },

    # ---------- Глава 3 ----------
    {
        "title": "Витамины, минералы и вода",
        "image": "micro.jpg",
        "emoji": ["🍊", "🥕", "🥬", "💧"],
        "caption": "Микронутриенты нужны в крошечных количествах, но без них не обойтись",
        "width": "75%",
        "lead": "Витамины и минералы нужны организму в миллиграммах и микрограммах, но без них "
                "не работают ни иммунитет, ни кости, ни кроветворение.",
        "blocks": [
            {
                "type": "heading", "text": "Витамины",
                "image": "vitamins.jpg", "emoji": ["🍋", "🥕", "🥜", "🥬"],
                "caption": "Витамины в продуктах", "width": "55%",
                "text_body": P(
                    "Витамины делят на водорастворимые (C и группа B) и жирорастворимые (A, D, E, K). "
                    "Первые не накапливаются и нужны регулярно, вторые запасаются в организме, а для их усвоения "
                    "нужны жиры в рационе. Основной источник витаминов — разнообразная еда, а не таблетки: "
                    "добавки принимают при подтверждённом дефиците и по рекомендации врача. "
                    "Слово «витамин» в 1912 году предложил биохимик Казимир Функ: от латинского "
                    "<i>vita</i> — «жизнь» и <i>amine</i> — «амин»."
                ) + FACT(
                    "В 1747 году шотландский корабельный врач Джеймс Линд провёл одно из первых "
                    "клинических испытаний: моряки, получавшие цитрусовые, быстро поправлялись от цинги. "
                    "Причину — нехватку витамина C — выяснили лишь спустя почти два столетия."
                )
            },
            {
                "type": "heading", "text": "Минералы",
                "image": "minerals.jpg", "emoji": ["🥛", "🥩", "🍌", "🐟"],
                "caption": "Источники кальция, железа, калия и йода", "width": "55%",
                "text_body": P(
                    "<b>Кальций</b> нужен костям и зубам (молочные продукты, кунжут, капуста, консервированные "
                    "сардины с косточками). <b>Железо</b> переносит кислород (красное мясо, печень, бобовые); "
                    "из растительных источников оно усваивается лучше вместе с витамином C. "
                    "<b>Калий</b> важен для сердца и мышц (бананы, картофель, бобовые). "
                    "<b>Йод</b> необходим щитовидной железе (морская рыба, йодированная соль)."
                )
            },
            {
                "type": "heading", "text": "Вода",
                "image": "water.jpg", "emoji": ["💧", "🥤", "🍵"],
                "caption": "Лучшие напитки — вода и несладкий чай", "width": "50%",
                "text_body": P(
                    "Вода участвует почти во всех процессах организма — от терморегуляции до транспорта веществ. "
                    "Единой нормы для всех нет: потребность зависит от климата, нагрузки и массы тела, "
                    "а часть воды мы получаем с едой. Общий ориентир для здорового взрослого — "
                    "около 1,5–2 литров жидкости в день. Лучшие напитки — вода и несладкий чай; "
                    "сладкие газировки и соки водой считать не стоит. "
                    "Простая подсказка: светло-соломенный цвет мочи обычно говорит о достаточном питье."
                )
            },
        ]
    },

    # ---------- Глава 4 ----------
    {
        "title": "Тарелка здорового питания",
        "image": "plate.jpg",
        "emoji": ["🍽️", "🥦", "🍗", "🍚"],
        "caption": "Сбалансированный приём пищи можно собрать «на глаз»",
        "width": "70%",
        "lead": "Считать каждый грамм необязательно. Есть простой способ собрать сбалансированный "
                "приём пищи — мысленно разделить тарелку на части.",
        "blocks": [
            {
                "type": "heading", "text": "Правило половины",
                "text_body": PLATE_HTML + P(
                    "Половину тарелки занимают овощи и фрукты — чем разнообразнее по цвету, тем лучше. "
                    "ВОЗ рекомендует съедать не менее 400 г овощей и фруктов в день (примерно пять порций). "
                    "Картофель в эту половину не входит: по составу он ближе к крахмалистым гарнирам."
                )
            },
            {
                "type": "heading", "text": "Четверть и четверть",
                "image": "plate_parts.jpg", "emoji": ["🌾", "🐔", "🫘", "🥚"],
                "caption": "Цельные злаки и белок", "width": "55%",
                "text_body": P(
                    "Одну четверть тарелки отдайте цельным злакам: гречке, бурому рису, овсянке, "
                    "цельнозерновому хлебу и макаронам. Другую — белку: рыбе, птице, яйцам, бобовым, орехам. "
                    "Красного и переработанного мяса лучше есть поменьше. Добавьте немного растительного масла "
                    "и запивайте водой."
                )
            },
            {
                "type": "heading", "text": "От пирамиды к тарелке",
                "text_body": P(
                    "В 1992 году Министерство сельского хозяйства США представило пищевую пирамиду. "
                    "Пирамиду критиковали за сложность и неточности, и в 2011 году её заменила простая "
                    "«Моя тарелка» (MyPlate). Тогда же Гарвардская школа общественного здравоохранения "
                    "предложила свою «Тарелку здорового питания» — наглядную схему без сложных подсчётов."
                ) + FACT(
                    "В гарвардской тарелке картофель не считается овощем, а сок рекомендуют ограничивать "
                    "одним небольшим стаканом в день: в нём почти нет клетчатки, зато много свободных сахаров."
                )
            },
        ]
    },

    # ---------- Глава 5 ----------
    {
        "title": "Режим, порции и осознанное питание",
        "image": "mindful.jpg",
        "emoji": ["⏰", "🥣", "🍴", "🙂"],
        "caption": "Важно не только что мы едим, но и как",
        "width": "70%",
        "lead": "Здоровый рацион — это не только состав тарелки, но и привычки вокруг неё: "
                "в какое время, в каком темпе и в каком состоянии мы едим.",
        "blocks": [
            {
                "type": "heading", "text": "Режим питания",
                "image": "schedule.jpg", "emoji": ["🌅", "☀️", "🌙"],
                "caption": "Регулярность важнее строгого расписания", "width": "50%",
                "text_body": P(
                    "Многим удобно три основных приёма пищи и один-два небольших перекуса, но универсального "
                    "расписания нет. Главное — регулярность: так проще не доводить себя до сильного голода, "
                    "после которого легко переесть. Удобный ориентир — завершать плотный ужин за два-три часа "
                    "до сна."
                )
            },
            {
                "type": "heading", "text": "Порции «на глаз»",
                "image": "portions.jpg", "emoji": ["🖐️", "✊", "🤲", "👍"],
                "caption": "Рука — удобная «линейка» для порций", "width": "55%",
                "text_body": P(
                    "Для приблизительной оценки можно использовать собственную руку: ладонь — порция белка, "
                    "кулак — порция овощей, пригоршня — порция крупы или гарнира, кончик большого пальца — "
                    "порция масла. Размер руки зависит от телосложения, поэтому метод подстраивается "
                    "под человека."
                )
            },
            {
                "type": "heading", "text": "Осознанное питание",
                "text_body": P(
                    "Старайтесь не есть перед экраном, не торопитесь и прислушивайтесь к сигналам голода "
                    "и сытости. Чувство насыщения доходит до мозга не сразу — обычно через 15–20 минут, "
                    "поэтому при быстрой еде легко съесть лишнее."
                ) + FACT(
                    "В Японии известен принцип «хара хати бу»: вставать из-за стола, когда сыт примерно "
                    "на восемьдесят процентов, а не «до отвала»."
                )
            },
        ]
    },

    # ---------- Глава 6 ----------
    {
        "title": "Мифы о питании",
        "image": "myths.jpg",
        "emoji": ["🤔", "❌", "✅"],
        "caption": "Отделяем мифы от фактов",
        "width": "55%",
        "lead": "Тема питания обросла множеством убеждений. Часть из них — полезные наблюдения, "
                "часть — давно опровергнутые мифы. Разберём самые популярные.",
        "blocks": [
            {
                "type": "heading", "text": "Миф: «После 18:00 есть нельзя»",
                "text_body": P(
                    "Дело не в часах, а в общем балансе за сутки и в качестве еды. Если вы ужинаете поздно — "
                    "выбирайте лёгкий ужин и оставляйте пару часов до сна."
                )
            },
            {
                "type": "heading", "text": "Миф: «Жиры вредны»",
                "text_body": P(
                    "Жиры необходимы организму. Вредит прежде всего избыток насыщенных и транс-жиров, "
                    "а орехи, оливковое масло и жирная рыба — часть здорового рациона. "
                    "К тому же в «обезжиренные» продукты для вкуса нередко добавляют сахар."
                )
            },
            {
                "type": "heading", "text": "Миф: «Детокс-диеты очищают организм»",
                "text_body": P(
                    "Очищением организма занимаются печень, почки, кишечник и кожа. Специальные «детокс»-соки "
                    "и чаи для этого не нужны, а жёсткие ограничения могут навредить."
                )
            },
            {
                "type": "heading", "text": "Миф: «Глютен вреден всем»",
                "text_body": P(
                    "Глютен — белок пшеницы, ржи и ячменя. Безглютеновое питание необходимо при целиакии и "
                    "некоторых других состояниях, но здоровым людям без показаний оно пользы не даёт. "
                    "Диагноз ставит врач."
                )
            },
            {
                "type": "heading", "text": "Миф: «Коричневый сахар полезнее белого»",
                "text_body": P(
                    "Разница в основном во вкусе и цвете: в тростниковом сахаре остаётся немного патоки. "
                    "По калорийности и влиянию на организм он почти не отличается от белого — "
                    "это всё тот же сахар."
                ) + FACT(
                    "Мёд, сиропы и фруктовые соки тоже содержат так называемые свободные сахара, "
                    "которые ВОЗ советует ограничивать, — даже если на упаковке написано «без добавленного сахара»."
                )
            },
        ]
    },

    # ---------- Глава 7 ----------
    {
        "title": "Этикетки, соль и сахар",
        "image": "label.jpg",
        "emoji": ["🏷️", "🧂", "🍬", "🔍"],
        "caption": "Упаковка многое рассказывает о продукте — если знать, куда смотреть",
        "width": "75%",
        "lead": "Грамотный покупатель смотрит не на яркую надпись на лицевой стороне упаковки, "
                "а на состав и таблицу пищевой ценности на обратной.",
        "blocks": [
            {
                "type": "heading", "text": "Читаем состав",
                "text_body": P(
                    "Ингредиенты перечисляются по убыванию массы: чем выше в списке, тем больше их в продукте. "
                    "Короткий список из понятных компонентов — хороший знак. Сахар может скрываться под "
                    "разными названиями: глюкозно-фруктозный сироп, патока, декстроза, мальтодекстрин, "
                    "инвертный сироп."
                )
            },
            {
                "type": "heading", "text": "Сахар",
                "image": "sugar.jpg", "emoji": ["🥤", "🍭", "🍫"],
                "caption": "Скрытый сахар в напитках и сладостях", "width": "50%",
                "text_body": P(
                    "ВОЗ рекомендует, чтобы свободные сахара давали менее 10% суточной энергии, а ещё лучше — "
                    "менее 5%: это около 25 г (примерно шесть чайных ложек) в день для взрослого. "
                    "Для сравнения: в банке сладкой газировки объёмом 330 мл бывает около 35 г сахара."
                )
            },
            {
                "type": "heading", "text": "Соль",
                "text_body": P(
                    "ВОЗ советует съедать не более 5 г соли в сутки — это примерно одна чайная ложка. "
                    "Большая часть соли поступает не из солонки, а из готовых продуктов: колбас, сыров, "
                    "хлеба, соусов, снеков и полуфабрикатов."
                )
            },
            {
                "type": "heading", "text": "Ультрапереработанные продукты",
                "text_body": P(
                    "Классификация NOVA, разработанная учёными из Бразилии, делит продукты по степени "
                    "промышленной переработки. К самой «переработанной» группе относятся, например, "
                    "сладкие газировки, снеки, лапша быстрого приготовления, многие готовые завтраки "
                    "и колбасные изделия. Обычно они богаты сахаром, солью и жирами и бедны клетчаткой. "
                    "Их разумно ограничивать, но «запрещать» совсем необязательно."
                )
            },
        ]
    },

    # ---------- Глава 8 ----------
    {
        "title": "Как перейти на правильное питание: привычки",
        "image": "habits.jpg",
        "emoji": ["📝", "🛒", "🥕", "👣"],
        "caption": "Маленькие шаги работают лучше, чем резкие перемены",
        "width": "70%",
        "lead": "Резкие перемены редко живут долго. Надёжнее двигаться маленькими шагами — "
                "по одной привычке за раз.",
        "blocks": [
            {
                "type": "heading", "text": "Маленькие шаги",
                "text_body": P(
                    "Добавьте порцию овощей к обеду, замените сладкую газировку водой или несладким чаем, "
                    "возьмите на перекус фрукт или горсть орехов вместо печенья. Когда один шаг станет "
                    "привычным, переходите к следующему. Это работает лучше, чем «с понедельника — "
                    "всё по-новому»."
                )
            },
            {
                "type": "heading", "text": "Планирование и покупки",
                "image": "shopping.jpg", "emoji": ["🛒", "🥬", "🍅", "🥕"],
                "caption": "Список покупок и заготовки экономят время", "width": "55%",
                "text_body": P(
                    "Составьте примерное меню на неделю и список покупок, а в магазин не ходите голодным. "
                    "Заготовки — сваренная крупа, нарезанные овощи, запечённая курица — экономят время "
                    "и выручают в напряжённые дни, когда так легко выбрать быстрый, но не самый полезный вариант."
                )
            },
            {
                "type": "heading", "text": "Не идеально, а в целом",
                "text_body": P(
                    "Кусок торта на дне рождения не перечёркивает здоровое питание: значение имеет общая "
                    "картина за недели и месяцы. Если случился «срыв», просто вернитесь к привычному режиму — "
                    "без наказаний и голодовок."
                )
            },
            {
                "type": "heading", "text": "Когда нужен специалист",
                "text_body": P(
                    "При хронических заболеваниях, беременности, пищевой аллергии или если вас беспокоит вес, "
                    "лучше обратиться к врачу или диетологу: индивидуальные рекомендации важнее общих. "
                    "Тот же совет — если мысли о еде вызывают сильную тревогу или чувство вины, "
                    "повторяются приступы переедания или жёсткие самоограничения."
                ) + FACT(
                    "Эта книжка носит познавательный характер и не заменяет консультацию врача.",
                    label="Важно!"
                )
            },
        ]
    },
]

TOTAL = len(PAGES)


# ---------- НАВИГАЦИЯ ----------
def go_to(p: int):
    st.session_state.page = max(0, min(TOTAL - 1, p))
    st.session_state.nav_key += 1
    st.rerun()


def render_bottom_nav():
    """Нижняя навигация — показывается на каждой странице (включая обложку и содержание)."""
    st.divider()
    c1, c2, c3 = st.columns([1, 2, 1])
    with c1:
        if st.button("⬅ Предыдущая", use_container_width=True, disabled=(st.session_state.page == 0)):
            go_to(st.session_state.page - 1)
    with c2:
        st.markdown(f'<div class="page-indicator">'
                    f'Страница {st.session_state.page + 1} из {TOTAL}</div>',
                    unsafe_allow_html=True)
    with c3:
        if st.button("Следующая ➡", use_container_width=True, disabled=(st.session_state.page == TOTAL - 1)):
            go_to(st.session_state.page + 1)
    st.progress((st.session_state.page + 1) / TOTAL)


def _do_jump(raw):
    """Общая логика быстрого перехода. Поле всегда возвращается в пустое состояние."""
    raw = (raw or "").strip()
    st.session_state["jump_input"] = ""
    try:
        n = int(raw)
    except ValueError:
        n = None
    if n is not None and 1 <= n <= TOTAL:
        st.session_state.page = max(0, min(TOTAL - 1, n - 1))
        st.session_state.nav_key += 1
    elif raw:
        st.session_state["jump_invalid"] = True  # тост покажется в теле скрипта


def _jump_changed():
    """Срабатывает по Enter (или уходу фокуса) в поле номера страницы."""
    _do_jump(st.session_state.get("jump_input", ""))


def _go_clicked():
    _do_jump(st.session_state.get("jump_input", ""))


# На случай, если в ссылке указали страницу, которой нет
st.session_state.page = max(0, min(TOTAL - 1, st.session_state.page))

# ---------- САЙДБАР ----------
with st.sidebar:
    st.markdown("### 🥗 Навигация")
    st.caption(f"Страница {st.session_state.page + 1} из {TOTAL}")

    c1, c2 = st.columns(2)
    with c1:
        if st.button("⬅ Назад", use_container_width=True, disabled=(st.session_state.page == 0)):
            go_to(st.session_state.page - 1)
    with c2:
        if st.button("Вперёд ➡", use_container_width=True, disabled=(st.session_state.page == TOTAL - 1)):
            go_to(st.session_state.page + 1)

    st.markdown("#### Быстрый переход")
    # Обычное поле БЕЗ формы: нет подсказок "Press Enter to apply".
    # Enter фиксирует значение -> срабатывает on_change -> переход.
    st.text_input("Номер страницы:", key="jump_input",
                  placeholder=f"1–{TOTAL}", on_change=_jump_changed)
    st.button("Перейти", use_container_width=True, on_click=_go_clicked)

    st.divider()
    st.markdown("### 🔖 Закладки")
    cur = st.session_state.page
    if cur in st.session_state.bookmarks:
        if st.button("Удалить закладку", use_container_width=True):
            st.session_state.bookmarks.discard(cur)
            st.rerun()
    else:
        if st.button("Добавить закладку", use_container_width=True):
            st.session_state.bookmarks.add(cur)
            st.rerun()

    if st.session_state.bookmarks:
        for b in sorted(st.session_state.bookmarks):
            if st.button(f"🔖 {b + 1}. {PAGES[b]['title']}",
                         key=f"bm_{b}", use_container_width=True):
                go_to(b)
    else:
        st.caption("Пока нет закладок.")

    # Русификация меню в шапке (Rerun / Settings / About и диалог настроек):
    # Streamlit не переводит свой интерфейс, поэтому маленький скрипт подменяет
    # английские надписи на русские прямо в странице. Он же следит за темой.
    _components_html("""
<script>
(function () {
    var doc = document;
    try { doc = window.parent.document; } catch (e) { doc = document; }
    var DICT = [
        [/^Rerun$/, "Перезапустить"],
        [/^Auto rerun$/, "Автоперезапуск"],
        [/^Clear cache$/, "Очистить кэш"],
        [/^Print$/, "Печать"],
        [/^Record screen$/, "Запись экрана"],
        [/^About$/, "О программе"],
        [/^Theme$/, "Тема"],
        [/^System$/, "Как в системе"],
        [/^Light$/, "Светлая"],
        [/^Dark$/, "Тёмная"],
        [/^Settings$/, "Настройки"],
        [/^Run on save$/, "Перезапускать при изменениях"],
        [/^Wide mode$/, "Широкий режим"],
        [/^Use system setting$/, "Как в системе"],
        [/^Close$/, "Закрыть"]
    ];
    function translate(root) {
        if (!root) return;
        var walker = doc.createTreeWalker(root, NodeFilter.SHOW_TEXT, null, false);
        var nodes = [];
        while (walker.nextNode()) nodes.push(walker.currentNode);
        nodes.forEach(function (n) {
            var t = (n.nodeValue || "").trim();
            for (var i = 0; i < DICT.length; i++) {
                if (DICT[i][0].test(t)) { n.nodeValue = n.nodeValue.replace(DICT[i][0], DICT[i][1]); return; }
            }
        });
    }
    // Тема: по яркости фона <body> определяем активную тему и вешаем класс book-dark.
    function isDarkTheme() {
        var bg = "";
        try { bg = doc.defaultView.getComputedStyle(doc.body).backgroundColor; } catch (e) { return false; }
        var p = bg.replace(/[^0-9,]/g, "").split(",");
        if (p.length < 3) { return false; }
        return (0.2126 * p[0] + 0.7152 * p[1] + 0.0722 * p[2]) < 128;
    }
    function applyTheme() {
        try { doc.body.classList.toggle("book-dark", isDarkTheme()); } catch (e) {}
    }
    // Прячем строку "Made with Streamlit vX.Y.Z" в меню настроек.
    function hideVersionBlock() {
        try {
            [].slice.call(doc.querySelectorAll('[data-testid="stMainMenuPopover"] span')).forEach(function (s) {
                if (/^Made with Streamlit/.test((s.textContent || "").trim())) {
                    s.style.display = "none";
                }
            });
            [].slice.call(doc.querySelectorAll('[data-testid="stMainMenuPopover"] button')).forEach(function (b) {
                var t = (b.getAttribute("aria-label") || "") + " " + (b.textContent || "");
                if (/copy version/i.test(t)) { b.style.display = "none"; }
            });
        } catch (e) {}
    }
    function tick() { translate(doc.body); applyTheme(); hideVersionBlock(); }
    function init() {
        tick();
        try { window.parent.__ruMenuReady = true; } catch (e) {}
        new MutationObserver(function () { tick(); })
            .observe(doc.body, { childList: true, subtree: true });
        // Страховка: меню и смена темы происходят без перезагрузки страницы.
        setInterval(tick, 250);
        doc.addEventListener("click", function () {
            setTimeout(tick, 60);
        }, true);
    }
    if (doc.readyState === "loading") { doc.addEventListener("DOMContentLoaded", init); } else { init(); }
})();
</script>
""", height=0)

if st.session_state.pop("jump_invalid", False):
    st.toast(f"Введите номер страницы от 1 до {TOTAL}")

# ---------- ОТРИСОВКА ----------
page = PAGES[st.session_state.page]

# ===== ОБЛОЖКА =====
if page.get("is_cover"):
    if (IMG_DIR / "cover.png").exists():
        show_image("cover.png", "", width="100%")
    elif (IMG_DIR / "cover.jpg").exists():
        show_image("cover.jpg", "", width="100%")
    else:
        st.markdown("""
<div class="illus" style="background: linear-gradient(160deg, #e8f5df 0%, #fdf6dc 55%, #fdf0dc 100%);
     border: 1px solid #e2d9c8; border-radius: 8px; padding: 3.5rem 1.5rem; text-align: center;
     box-shadow: 0 3px 14px rgba(80,60,30,.12); margin: .5rem 0 1rem 0;">
  <div style="font-size: 3.2rem; letter-spacing: .4rem; line-height: 1.3;">🥦🍎🥕🍋</div>
  <div style="font-family: 'PT Serif', Georgia, serif; font-size: 2.6rem; font-weight: 700;
       color: #2e5e2a; margin: 1.4rem 0 .4rem 0; line-height: 1.15;">Правильное<br>питание</div>
  <div style="width: 80px; height: 3px; background: #4c8c3a; margin: 1rem auto; border-radius: 2px;"></div>
  <div style="font-family: 'PT Sans', Arial, sans-serif; font-size: 1.05rem; color: #5a5446;
       max-width: 460px; margin: 0 auto; line-height: 1.5;">
       Интерактивная книжка о том, что, как и зачем мы едим</div>
  <div style="font-size: 2.4rem; letter-spacing: .5rem; margin-top: 1.8rem;">🥗🥑🍞🐟</div>
</div>
""", unsafe_allow_html=True)
    render_bottom_nav()
    st.stop()

# ===== СОДЕРЖАНИЕ =====
if page.get("is_toc"):
    st.markdown("""
    <div class="book-content">
        <div class="toc-title">Содержание</div>
        <div class="toc-sub">Выберите главу для чтения</div>
    """, unsafe_allow_html=True)

    toc_html = '<ul class="toc-list">'
    for i, p in enumerate(PAGES):
        if i in (0, 1):
            continue
        mark = " 🔖" if i in st.session_state.bookmarks else ""
        toc_html += (f'<li><a href="?page={i}" target="_self"><span class="toc-num">{i - 1}.</span>'
                     f'<span class="toc-title-text">{p["title"]}{mark}</span>'
                     f'<span class="toc-dots"></span><span class="toc-page">{i + 1}</span></a></li>')
    toc_html += '</ul>'

    st.markdown(toc_html, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
    render_bottom_nav()
    st.stop()

# ===== ОБЫЧНАЯ СТРАНИЦА =====
chapter_no = st.session_state.page - 1
running_left = "Правильное питание"
running_right = f"Глава {chapter_no}"

st.markdown(f"""
<div class="book-content">
    <div style="display:flex; justify-content:space-between; border-bottom:1px solid #e2d9c8; padding-bottom:.6rem; margin-bottom:2rem; font-family:'PT Sans'; font-size:.78rem; letter-spacing:.12em; text-transform:uppercase; color:#9a8f7d;">
        <span>{running_left}</span><span>{running_right}</span>
    </div>
    <h2 style="font-family:'PT Serif'; font-size:1.9rem; font-weight:700; color:#2e5e2a; text-align:center; margin:0 0 .4rem 0;">{page['title']}</h2>
    <div style="width:70px; height:3px; background:#4c8c3a; margin:.9rem auto 2rem auto; border-radius:2px;"></div>
""", unsafe_allow_html=True)

if page.get("image"):
    show_image(page["image"], page.get("caption", ""),
               width=page.get("width", "100%"), emoji=page.get("emoji"), big=True)

if page.get("lead"):
    st.markdown(
        f'<p class="lead" style="font-size:1.08rem; line-height:1.75; text-align:justify; margin:0 0 .85rem 0; text-indent:0;">{page["lead"]}</p>',
        unsafe_allow_html=True)

# --- ВЫВОДИМ БЛОКИ С КАРТИНКАМИ ---
for block in page.get("blocks", []):
    if block.get("type") == "heading":
        st.markdown(
            f'<h3 style="color:#2e5e2a; font-size:1.25rem; margin-top:1.8rem; margin-bottom:0.5rem;">{block["text"]}</h3>',
            unsafe_allow_html=True)

        if block.get("image"):
            show_image(block["image"], block.get("caption", ""),
                       width=block.get("width", "100%"), emoji=block.get("emoji"), big=False)

        if block.get("text_body"):
            st.markdown(block["text_body"], unsafe_allow_html=True)

# --- ФИНАЛ КНИЖКИ ---
if st.session_state.page == TOTAL - 1:
    st.markdown(
        '<div style="text-align:center; margin-top:2.2rem; font-size:1.15rem; '
        'font-family: PT Serif, Georgia, serif; color:#9a8f7d;">🍎 Приятного аппетита и крепкого здоровья! 🥦</div>',
        unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)

# ---------- НИЖНЯЯ НАВИГАЦИЯ ----------
render_bottom_nav()
