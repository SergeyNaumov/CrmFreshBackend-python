# Константы сайта конструктора (сервис «Настройки»).
# Поля и порядок (табы) заданы здесь статически — единый источник для всех
# DS-проектов. Значения хранятся в таблице `const` (name/value/project_id).

# (tab, name, description, type)
CONST_FIELDS = [
    ('main',   'orgname',       'Название компании',              'text'),
    ('main',   'slogan',        'Слоган',                         'text'),
    # Текст под логотипом в подвале. Единый с полем «Footer слоган» в
    # конструкторе (Шапка и подвал → Подвал): конструктор читает и пишет
    # эту же константу (routes/svcmsadmin/page_constructor/__init__.py).
    ('main',   'footer_slogan', 'Footer слоган',                  'textarea'),
    ('main',   'logo',          'Логотип',                        'file'),
    ('main',   'favicon',       'Favicon (иконка сайта, .svg/.png/.ico)', 'file'),
    ('main',   'good_placeholder','Фотозаглушка для товаров без фото (svg или png)', 'file'),
    ('main',   'phone',         'Телефон',                        'text'),
    ('main',   'phone_raw',     'Телефон (для ссылки tel:)',      'text'),
    ('main',   'email',         'E-mail',                         'text'),
    ('main',   'email_for_zakaz', 'Email для заказов из корзины', 'text'),
    ('main',   'email_for_feedback', 'Email для заявок с форм',   'text'),
    ('main',   'phones',        'Доп. телефоны (через запятую)',  'text'),
    ('main',   'work_time',     'Режим работы',                   'text'),
    # Вид шапки и строка поиска — глобальные для всего проекта (одна шапка
    # на всех страницах). Раньше задавались на каждой странице в блоке
    # header; страницы читают эти значения (sites/lib/dsengine/page.py).
    ('main',   'header_layout', 'Вид шапки',                      'select'),
    ('main',   'header_search', 'Строка поиска в шапке',          'select'),
    # Строка-ссылка в топбаре (например «Бесплатная доставка от 5 000 ₽»).
    # Текст и адрес редактируются здесь; пустой текст — строка не выводится.
    ('main',   'topbar_note',     'Текст в топбаре',               'text'),
    ('main',   'topbar_note_url', 'Ссылка для текста в топбаре',   'text'),
    # Заголовок главной (блок h1) и его выключатель. Текст читает
    # block/h1.html; main_h1_show=0 — блок не рендерится (без правки страниц).
    ('main',   'main_h1',         'Заголовок на главной (H1)',     'text'),
    ('main',   'main_h1_show',    'Показывать заголовок на главной', 'select'),

    ('addr',   'address',       'Адрес',                          'textarea'),
    ('addr',   'map_lat',       'Широта',                         'text'),
    ('addr',   'map_lon',       'Долгота',                        'text'),

    ('social', 'vk',            'ВКонтакте',                      'text'),
    ('social', 'ok',            'Одноклассники',                  'text'),
    ('social', 'rutube',        'Rutube',                         'text'),
    ('social', 'dzen',          'Дзен',                           'text'),
    ('social', 'max',           'MAX',                            'text'),

    ('seo',    'ym_id',         'ID Яндекс.Метрики',              'text'),
    ('seo',    'counter',       'Счётчики сайта',                 'textarea'),
    ('seo',    'copyright',     'Копирайт',                       'text'),

    # Яндекс.Маркет: значения уходят в автогенерируемый /catalog.yml
    # (sites/lib/seo_files.py::catalog_yml), в коде ничего не хардкодим.
    ('shop',   'delivery_cost', 'Стоимость доставки, ₽ (catalog.yml; пусто — доставку не выгружать)', 'text'),
    ('shop',   'delivery_days', 'Срок доставки (например 1-3)',   'text'),
    ('shop',   'pickup',        'Самовывоз: 1 — да, 0 — нет',     'text'),

    ('req',    'legal_name',    'Полное наименование',            'text'),
    ('req',    'short_name',    'Сокращённое наименование',       'text'),
    ('req',    'inn',           'ИНН',                            'text'),
    ('req',    'ogrn',          'ОГРН / ОГРНИП',                  'text'),
    ('req',    'legal_address', 'Юридический адрес',              'textarea'),
    ('req',    'fact_address',  'Фактический адрес',              'textarea'),
    ('req',    'post_address',  'Почтовый адрес',                 'textarea'),
    ('req',    'director',      'Руководитель',                   'text'),
    ('req',    'bank',          'Банк',                           'text'),
    ('req',    'rs',            'Расчётный счёт',                 'text'),
    ('req',    'corr_account',  'Корр. счёт',                     'text'),
    ('req',    'bik',           'БИК',                            'text'),

    # SEO-шаблоны: движок применяет их, когда в карточке сущности
    # соответствующие поля пустые (sites/lib/dsengine/process_page.py::
    # promo_from_templates). Плейсхолдеры: {header}, {anons}, {orgname},
    # {price}, {rubric}, {date}, {id}. Пример: «{header} — купить в {orgname}».
    ('tpl', 'seo_news_title',          'Новости: Title',        'text'),
    ('tpl', 'seo_news_description',    'Новости: Description',  'text'),
    ('tpl', 'seo_news_keywords',       'Новости: Keywords',     'text'),
    ('tpl', 'seo_article_title',       'Статьи: Title',         'text'),
    ('tpl', 'seo_article_description', 'Статьи: Description',   'text'),
    ('tpl', 'seo_article_keywords',    'Статьи: Keywords',      'text'),
    ('tpl', 'seo_good_title',          'Товары: Title',         'text'),
    ('tpl', 'seo_good_description',    'Товары: Description',   'text'),
    ('tpl', 'seo_good_keywords',       'Товары: Keywords',      'text'),
    ('tpl', 'seo_service_title',       'Услуги: Title',         'text'),
    ('tpl', 'seo_service_description', 'Услуги: Description',   'text'),
    ('tpl', 'seo_service_keywords',    'Услуги: Keywords',      'text'),
    ('tpl', 'seo_catalog_title',       'Рубрики каталога: Title',       'text'),
    ('tpl', 'seo_catalog_description', 'Рубрики каталога: Description', 'text'),
    ('tpl', 'seo_catalog_keywords',    'Рубрики каталога: Keywords',    'text'),
]

# Значения для select-полей шапки (тип поля — 'select', значения — values).
HEADER_LAYOUT_VALUES = [
    {'v': 'search-row', 'd': 'С поиском в строке (лого + поиск, меню под ними)'},
    {'v': 'classic',    'd': 'Классическая (меню в строке с лого, поиск ниже)'},
    {'v': 'two',        'd': 'Двухстрочная (поиск в строке с лого)'},
    {'v': 'center',     'd': 'Центрированная'},
    {'v': 'minimal',    'd': 'Минимальная (без топбара и меню)'},
    {'v': 'mini',       'd': 'Компактная (бургер, без поиска)'},
]

HEADER_SEARCH_VALUES = [
    {'v': '1', 'd': 'Показывать'},
    {'v': '0', 'd': 'Скрыть'},
]

# Выключатель заголовка главной (block/h1.html): 0 — скрыть, пусто/1 — показать.
MAIN_H1_SHOW_VALUES = [
    {'v': '1', 'd': 'Показывать'},
    {'v': '0', 'd': 'Скрыть'},
]

# --- Подсказки к SEO-шаблонам ------------------------------------------------
# Движок подставляет значения из записи (sites/lib/dsengine/process_page.py::
# _seo_context). Набор переменных зависит от раздела; под каждым полем
# показываем только его переменные, общую расшифровку — под вкладкой.
SEO_VARS_DOC = (
    '{header} — заголовок записи; {h1} — H1 страницы (если пусто — заголовок); '
    '{anons} — анонс; {orgname} — название компании; {price} — цена; '
    '{brand} — бренд; {rubric} — рубрика каталога; {date} — дата публикации; '
    '{id} — код записи. Набор зависит от раздела; незаполненные поля '
    'подставляются пустыми.'
)

SEO_VAR_LIST = {
    'good':    '{header}, {h1}, {anons}, {price}, {brand}, {rubric}, {orgname}, {id}',
    'service': '{header}, {h1}, {anons}, {price}, {orgname}, {id}',
    'news':    '{header}, {h1}, {anons}, {date}, {orgname}, {id}',
    'article': '{header}, {h1}, {anons}, {date}, {orgname}, {id}',
    'catalog': '{header}, {h1}, {anons}, {orgname}, {id}',
}

# Дополнительные параметры полей по имени константы.
FIELD_EXTRA = {
    'header_layout': {'values': HEADER_LAYOUT_VALUES},
    'header_search': {'values': HEADER_SEARCH_VALUES},
    'main_h1_show': {'values': MAIN_H1_SHOW_VALUES},
    'email_for_zakaz': {
        'add_description': (
            'Только заказы из корзины. Несколько адресов — через запятую. '
            'Если поле пустое, письма о заказах не отправляются.'
        ),
    },
    'email_for_feedback': {
        'add_description': (
            'Все формы сайта (обратный звонок, вопросы, отзывы и др.), кроме заказов '
            'из корзины. Несколько адресов — через запятую. Если поле пустое, '
            'заявки идут на основной «E-mail» выше.'
        ),
    },
    'footer_slogan': {
        'add_description': (
            'Текст под логотипом в подвале сайта. Общий с полем «Footer слоган» '
            'в конструкторе (Шапка и подвал → Подвал). Если поле пустое, выводится '
            'текст по умолчанию: «<Название компании> — товары и услуги с гарантией '
            'качества и доставкой по всей России».'
        ),
    },
}
# Подсказка под каждым полем SEO-шаблона (title/description/keywords).
FIELD_EXTRA.update({
    f'seo_{kind}_{field}': {
        'add_description': f'Плейсхолдеры: {vars_list}',
    }
    for kind, vars_list in SEO_VAR_LIST.items()
    for field in ('title', 'description', 'keywords')
})

# Порядок табов: (имя, заголовок, подсказка под вкладкой).
CONST_TABS = [
    ('main',   'Основное', ''),
    ('addr',   'Адрес и карта', ''),
    ('social', 'Соцсети', ''),
    ('seo',    'Счётчики и SEO', ''),
    ('shop',   'Магазин (Яндекс.Маркет)', ''),
    ('req',    'Реквизиты', ''),
    ('tpl',    'SEO-шаблоны', SEO_VARS_DOC),
]


async def permissions(form):
    project = form.request.state.project
    project_id = project['project_id']

    form.fields = []
    for tab, name, desc, ftype in CONST_FIELDS:
        field = {'name': name, 'description': desc, 'type': ftype, 'tab': tab}
        field.update(FIELD_EXTRA.get(name) or {})
        form.fields.append(field)
    form.tabs = [
        {'name': name, 'description': desc, 'add_description': hint}
        for name, desc, hint in CONST_TABS
    ]

    form.filedir = f"./files/project_{project_id}"
    form.filedir_http = f"/files/project_{project_id}"
    form.foreign_key = 'project_id'
    form.foreign_key_value = project_id


events = {'permissions': permissions}
