import importlib,os
from fastapi import  Request
import json

# def get_product_options():
#   options=s.db.query(
#     query='''
#       select options from project where project_id=%s
#     ''',
#     values=[s.manager['project_id']],
#     onevalue=1
#   )
#   options_on={}
#   if options:
    
#     for o in options.replace(';;',';').split(';'):
#       if o: options_on[o]=True
#   return options_on



# «Файлы для поисковиков»: произвольные файлы домена из таблицы files
# (/robots.txt, /sitemap.xml, /AGENTS.md, /rrrxxx …). Общий пункт для всех
# проектов svcmsmanager — конфиг `files` (как в легаси-менеджере), записи
# считаются по текущему project_id (conf/robot_files/events.py).
# Имя конфига — robot_files: URL /manager/edit_form/files/... пересекается
# со статикой у nginx, легаси-имя `files` больше не используем (таблица
# данных при этом остаётся `files`).
FILES_MENU_ITEM={
  'header':'Файлы для поисковиков',
  'value':'admin-table',
  'type':'vue',
  'child':[],
  'icon':'fa fa-file-code',
  'params':{'config':'robot_files'},
}

# Имена конфигов того же сервиса у старых проектов (left_menu.py):
# `files` и `find_files` (5759) — встроенный пункт не дублируем.
FILES_CONFIG_NAMES=('robot_files','files','find_files')


# Порядок и группы левого меню для DS-сайтов (меню из ds_options).
# Свёрнутый список: (заголовок группы, иконка, [(config|value, новый заголовок)]).
# Пункты, которых нет в проекте (выключены в ds_options_project), пропускаются;
# неизвестные пункты добавляются в конец группы «Контент».
DS_MENU_LAYOUT=[
  ('Общие настройки','fa fa-cogs',[
    ('ds_const','Настройки'),
    (FILES_CONFIG_NAMES,'Файлы для поисковиков'),
    ('ds-api',None),
    ('ds-data',None),
  ]),
  ('Меню','fa fa-bars',[
    ('ds_top_menu',None),
    ('ds_bottom_menu',None),
  ]),
  ('Контент','fa fa-folder-open',[
    ('ds_text',None),
    ('ds_text_block','Текстовые блоки'),
    ('ds_catalog','Каталог'),
    ('ds_params_catalog',None),
    ('ds_good',None),
    ('ds_params',None),
    ('ds_brands',None),
    ('ds_news',None),
    ('ds_article',None),
    ('ds_service',None),
    ('ds_slider','Слайдер'),
    ('ds_certificates',None),
    ('ds_employee',None),
    ('ds_galery',None),
    ('ds_video',None),
    ('ds_reviews',None),
    ('ds_advantages',None),
    ('ds_clients',None),
    ('ds_doc',None),
    ('ds_filials','Филиалы/адреса'),
  ]),
  ('Заявки/заказы','fa fa-shopping-cart',[
    ('ds_form_submit',None),
    ('ds_zakaz','Заказы'),
    ('ds_delivery_methods','Способы доставки'),
  ]),
]

def _item_key(m):
  """Ключ пункта меню: config из params либо value."""
  return (m.get('params') or {}).get('config') or m.get('value')

def _match(m, key):
  """key: строка или кортеж имён (config|value)."""
  if isinstance(key, tuple):
    return _item_key(m) in key
  return _item_key(m) == key

def _group_ds_menu(items):
  """Группировка плоского меню ds_options по DS_MENU_LAYOUT.

  Сверху остаются «Главная» и «Перейти на сайт»; «Филиалы» переименовываются
  в «Филиалы/адреса», «Рубрики товаров» → «Каталог», «Корзина и заказы» →
  «Заказы», «Промо-слайдер» → «Слайдер» (новые заголовки только если пункт
  найден по своему config)."""
  top=[m for m in items if m.get('value')=='mainpage'
       or m.get('type')=='newtab']
  used=set(id(m) for m in top)
  rest=[m for m in items if id(m) not in used]
  result=list(top)
  for header, icon, keys in DS_MENU_LAYOUT:
    child=[]
    for key, title in keys:
      for m in list(rest):
        if _match(m, key) and id(m) not in used:
          used.add(id(m))
          if title:
            m=dict(m); m['header']=title
          child.append(m)
          break
    if child:
      result.append({
        'header':header, 'value':'', 'type':'src',
        'icon':icon,
        # «Контент» раскрыт по умолчанию (фронт: left_menu_item.vue is_open/show)
        'show':header=='Контент',
        'child':child,
      })
  # нераспознанные пункты — в конец последней группы (Контент), если она есть
  leftover=[m for m in rest if id(m) not in used]
  if leftover:
    target=next((g for g in result if g.get('header')=='Контент'), None)
    if target is not None:
      target['child'].extend(leftover)
    else:
      result.extend(leftover)
  return result



def _menu_configs(items):
  """Все config в пунктах меню (рекурсивно по child)."""
  found=set()
  for m in items or []:
    cfg=(m.get('params') or {}).get('config')
    if cfg:
      found.add(cfg)
    found|=_menu_configs(m.get('child'))
  return found


async def left_menu(request: Request):
  s = request.state.engine
  errors=[]
  manager=request.state.manager
  manager_menu_table=None
  #print('MANAGER: ',request.state.manager)

    
  #s.pre('5555')  

  left_menu_data=[
    {
      'header':'Главная',
      'value':'mainpage',
      'type':'vue',
      'child':[],
      'icon':'fa fa-arrow-right',
      
    },
    {
      'header':'Импорт / экспорт данных',
      'value':'ds-data',
      'type':'vue',
      'child':[],
      'icon':'fa fa-exchange-alt',
    },
    {
      'header':'API и интеграции',
      'value':'ds-api',
      'type':'vue',
      'child':[],
      'icon':'fa fa-plug',
    },
    {
      'header':'Перейти на сайт',
      'value':f'http://{manager["host"]}',
      'type':'newtab',
      'child':[],
      'icon':'fa fa-arrow-right',
    },
    # {
    #   'header':'Руководство пользователя',
    #   'value':'https://help.design-b2b.com/',
    #   'type':'newtab',
    #   'child':[],
    #   'icon':'fa fa-arrow-right',

    # },
    #standart_service,
    #extended_service
  ]
  project_id=request.state.project['project_id']
  menu_from_options=False # меню собрано из ds_options (а не из project left_menu.py)
  path_to_menu=f'./conf_projects/project_{project_id}/left_menu.py'
  if os.path.isfile(path_to_menu): # Загружаем меню из файла
    #return {'file':'exists'}
    try:
      module_path=f'conf_projects.project_{project_id}.left_menu'
      module=importlib.import_module(module_path)
      _list=module.left_menu
      for m in _list:
        # ds_params_good в левом меню не выводим ни в каких проектах.
        if (m.get('params') or {}).get('config') == 'ds_params_good':
          continue
        left_menu_data.append(m)
    except SyntaxError as e:
      errors.append(f'Ошибка синтаксиса в {path_to_menu}')
  else: # Формируем меню из опций проекта (ds_options + ds_options_project)
      menu_from_options=True
      # Иерархия: выключенный родитель (например «Товары») скрывает своих
      # потомков (каталог, характеристики, бренды, корзину и заказы).
      # См. db/migrate_ds_options_tree.py и lib/dsengine/options.py.
      all_opts=await s.db.query(
        query='SELECT id,header,icon,tool,type,config,is_menu,parent_id '
              'FROM ds_options ORDER BY sort,id',
        errors=errors,
      ) or []
      proj_opts=await s.db.query(
        query='SELECT option_id FROM ds_options_project WHERE project_id=%s',
        values=[project_id],
        errors=errors,
      ) or []
      enabled={int(r['option_id']) for r in proj_opts}
      by_id={int(o['id']): o for o in all_opts}

      def _option_on(option_id):
        seen=set()
        cur=by_id.get(option_id)
        while cur is not None:
          oid=int(cur['id'])
          if oid in seen: # защита от цикла
            break
          seen.add(oid)
          if oid not in enabled:
            return False
          pid=cur.get('parent_id')
          cur=by_id.get(int(pid)) if pid else None
        return True

      opts=[o for o in all_opts
            if o.get('is_menu') and o.get('config')!='ds_params_good'
            and _option_on(int(o['id']))]
      if opts:
        for o in opts:
          item={
            'header':o['header'],
            'value':o['tool'],
            'type':o['type'] or 'vue',
            'icon':o['icon'],
            'child':[],
          }
          if o.get('config'):
            item['params']={'config':o['config']}
          left_menu_data.append(item)
      else: # фолбэк: прежний источник (struct_public + project_menu)
        left_menu_data.append(await get_standart_service(request,errors))
        left_menu_data.append(await get_extended_service(request,errors))

  # «Файлы для поисковиков» — встроенный пункт (таблица files, config `files`)
  # сразу после «API и интеграции». Если проектный left_menu.py уже объявляет
  # сервис файлов (files/robot_files/find_files, в т.ч. внутри группы) —
  # встроенный не добавляем.
  menu_configs=_menu_configs(left_menu_data)
  if not (menu_configs & set(FILES_CONFIG_NAMES)):
    idx=next((i+1 for i,m in enumerate(left_menu_data)
              if m.get('value')=='ds-api'), len(left_menu_data))
    left_menu_data.insert(idx, dict(FILES_MENU_ITEM))

  if menu_from_options:
    left_menu_data=_group_ds_menu(left_menu_data)

  manager= await s.db.query(
    query='select manager_id id,login from manager where login=%s',
    values=[manager['login']],
    onerow=1,
  )


  return {
    'left_menu':left_menu_data,

    'manager':manager,
    'errors':errors,
    'success': not len(errors),
  }
  
# Получение стандартных сервисов
async def get_standart_service(request,errors): # Получение стандартных сервисов
  s = request.state.engine
  project_id=request.state.project['project_id']
  standart_service={
      'header':'Стандартные сервисы',
      'value':'https://help.design-b2b.com/',
      'icon':'fa fa-sitemap',
      'type':'src',
      'child':[],
  }
  #print("srv: ",serv_list)
  serv_list= await s.db.query(
      query='''
        SELECT
          header,link,json
        FROM
          struct_public sp, project_struct_public psp
        WHERE sp.struct_public_id=psp.struct_public_id and psp.project_id=%s
       ''',
       errors=errors,
       values=[project_id]
  )

  for srv in serv_list:
    try:
      data = json.loads(srv['json'])
      standart_service['child'].append(data)
    except ValueError as e:
      errors.append([f"При чтении struct_public: routes/svcms/left_menu.py: {srv['header']} - ошибка парсинга JSON {e}"])

  return standart_service




# Получение расширенных сервисов
async def get_extended_service(request,errors):
    s = request.state.engine
    project_id=request.state.project['project_id']
    extended_service={
      'header':'Расширенные сервисы',
      'value':'https://help.design-b2b.com/',
      'icon':'fas fa-star',
      'type':'src',
      'child':[
        # {
        #   'header':'Руководство пользователя',
        #   'value':'https://help.design-b2b.com/',
        #   'type':'src',
        #   'child':[],
        # }
      ],
    }
    
    #print('GET_EXTENDED')
    serv_list=await s.db.query(
      query='select header,json from project_menu where project_id=%s order by sort',
      values=[project_id],
      debug=1,
      errors=errors,
    )
    for srv in serv_list:
      try:
        data = json.loads(srv['json'])
        extended_service['child'].append(data)
      except ValueError as e:
        errors.append([f"При чтении project_menu (get_extended_service): routes/svcms/left_menu.py: {srv['header']} - ошибка парсинга JSON {e}"])
    #print('serv_list:',serv_list)
    return extended_service