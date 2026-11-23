import importlib,os,re,sys

from lib.session import project_get_permissions_for, get_permissions_for, session_start

#from lib.engine import s
from lib.core import exists_arg

from config import config as sysconfig
from lib.CRM.form import Form
import copy


def need_only_read(form):
  w1=True #(form.script=='admin_table' and form.action=='edit')
  #w2=(form.script=='memo' and form.action=='get_data')
  #w3=(form.script=='find_results')
  if w1: #  or w2 or w3
    return True

  return False

async def get_cur_role(s, **arg):
  form=arg['form']
  if(form.config == 'manager'):
    return arg['login']
  
  manager_table='manager'
  manager_role_table='manager_role'
  if s.use_project:
      manager_role_table='project_manager_role'
      manager_table='project_manager'
  
  r = await s.db.query(
    query="""
      SELECT
        m2.login
      FROM
        """+manager_table+' m JOIN '+manager_role_table+""" mr ON (m.id = mr.manager_id)
        JOIN """+manager_table+""" m2  ON (m2.id = mr.role AND m.current_role = m2.id)
      WHERE m.login=%s
    """,
    values=[arg['login']],
    onevalue=1,
    errors=form.errors
  )

  if r:
    #del r['password']
    return r
  else:
    return arg['login']

def dynamic_import(module):
    return importlib.import_module(module)

# configs={}
#   #'test':config_test,
#   #'manager_menu':config_manager_menu


# folders = os.listdir('./conf')
# for f in folders:
#   if f !='__pycache__' and os.path.isdir('./conf/'+f) and os.path.isfile('./conf/'+f+'/__init__.py'):

#     cur_module=dynamic_import('conf.'+f)
#     configs[f]=cur_module.Config


class error():
  def __init__(self,errors):
      self.errors=errors
      self.success=0

      

# События для полей из events_for_fields.py (и для структур из body).
FIELD_EVENTS = (
  'permissions','before_code',
  'before_insert', 'before_update', 'before_save',
  'before_insert_code', 'before_update_code', 'before_save_code','before_delete_code',
  'after_add',
  'after_insert', 'after_update', 'after_save',
  'after_insert_code','after_update_code','after_save_code','after_delete_code',
  'code','slide_code',
  'filter_code',
)


# Загрузка уникальной структуры проекта (config=struct_<project_id>_<name>) из
# таблицы struct. Поле body -- исходник Python-модуля с form/events/events_for_fields
# (аналог легаси, где body был perl-конфигом и eval-ился в edit_form.pl).
async def load_form_from_struct_db(request, arg):
  form = False
  errors = []
  config = arg['config']
  if not re.match(r'^struct_\d+_.+$', config):
    return [form, errors]

  s = request.state.engine
  try:
    row = await s.db_read.query(
      query='SELECT body, enabled FROM struct WHERE table_name=%s LIMIT 1',
      values=[config],
      onerow=1,
      errors=errors,
    )
  except Exception as e:
    errors.append(f'ошибка загрузки структуры {config}: {e}')
    return [form, errors]

  if not row or not row.get('body'):
    return [form, errors]

  ns = {}
  try:
    exec(row['body'], ns)
  except Exception as e:
    errors.append(f'ошибка в описании структуры {config}: {e}')
    return [form, errors]

  form_data = copy.deepcopy(ns.get('form') or {})
  if not form_data:
    return [False, []]
  if isinstance(ns.get('events'), dict):
    form_data['events'] = ns['events']

  try:
    form = Form(arg)
    form.load_data(form_data)
  except Exception as e:
    errors.append(f'ошибка формы структуры {config}: {e}')
    return [False, errors]

  evf = ns.get('events_for_fields')
  if isinstance(evf, dict):
    for f in form.fields:
      if 'name' in f and f['name'] in evf:
        for event_name in FIELD_EVENTS:
          if event_name in evf[f['name']]:
            f[event_name] = evf[f['name']][event_name]

  return [form, errors]


# mtime конфиг-модулей: importlib кэширует их в sys.modules, поэтому правки
# (в т.ч. в /var/www за симлинками) не подхватывались без рестарта процесса.
_CONFIG_MTIME = {}


def import_module_fresh(full_name, file_path):
  """Импорт модуля с перезагрузкой при изменении файла (по mtime)."""
  mtime = os.path.getmtime(file_path)
  if full_name in sys.modules and _CONFIG_MTIME.get(full_name) == mtime:
    return sys.modules[full_name]
  if full_name in sys.modules:
    module = importlib.reload(sys.modules[full_name])
  else:
    module = importlib.import_module(full_name)
  _CONFIG_MTIME[full_name] = mtime
  return module


def load_form_from_dir(confdir,conflib_dir, arg):
  form=False
  errors=[]
  module_dir=conflib_dir.replace('/','.')

  if os.path.isdir(f"{confdir}/{arg['config']}") and os.path.isfile(f"{confdir}/{arg['config']}/__init__.py"):
    try:
      #print(f"import_module: {module_dir}.{arg['config']}")
      module=import_module_fresh(
        f"{module_dir}.{arg['config']}",
        f"{confdir}/{arg['config']}/__init__.py"
      )

      form_data=copy.deepcopy(module.form)

    except SyntaxError as e:
      errors.append(f"Ошибка при загрузке конфига - 1 {arg['config']}: {e}")
    except ModuleNotFoundError as e:
      errors.append(f"Ошибка при загрузке конфига - 2 {arg['config']}: {e}")
    except Exception as e:
      errors.append(f"ошибка при обработке конфига - 3 {arg['config']}: {e}")

    if not len(errors) and os.path.isfile(f"{confdir}/{arg['config']}/events.py"):
      try:
        module=import_module_fresh(
          module_dir+'.'+arg['config']+'.events',
          f"{confdir}/{arg['config']}/events.py"
        )
        form_data['events']=module.events
      except SyntaxError as e:
        errors.append(f"Ошибка при загрузке конфига - 4 {arg['config']}/events.py: {e}")
      except ModuleNotFoundError as e:
        errors.append(f"Ошибка при загрузке конфига - 5 {arg['config']}/events.py: {e}")
      except Exception as e:
        errors.append(f"ошибка при обработке конфига -6 {arg['config']}: {e}")

    if not len(errors):
      form=Form(arg)  
      form.load_data(form_data)
    
    if not len(errors) and  os.path.isfile(f"{confdir}/{arg['config']}/events_for_fields.py"):
      try:
        module=import_module_fresh(
          module_dir+'.'+arg['config']+'.events_for_fields',
          f"{confdir}/{arg['config']}/events_for_fields.py"
        )
        events=module.events
        for f in form.fields:
          if 'name' not in f:
            form.errors.append(f'{f["description"]}: не указано имя!')
            break

          if f['name'] in events:
            # все возможные события
            for event_name in (
              'permissions','before_code',

              'before_insert', 'before_update', 'before_save',
              'before_insert_code', 'before_update_code', 'before_save_code','before_delete_code',

              'after_add', # для memo
              'after_insert', 'after_update', 'after_save',
              'after_insert_code''after_update_code','after_save_code','after_delete_code',
              
              'code','slide_code',
              
              'filter_code',
            ):
              if event_name in events[f['name']]:
                f[event_name]=events[f['name']][event_name]

      except SyntaxError as e:
          errors.append(f"Ошибка при загрузке конфига -7 {arg['config']}/events_for_fields.py: {e}")
      except ModuleNotFoundError as e:
          errors.append(f"Ошибка при загрузке конфига -8 {arg['config']}/events_for_fields: {e}")
          
      #print('FIELDS:',form.fields)
        

  return [form,errors]

async def read_config(**arg):
  
  if not(request:=exists_arg('request',arg)):
  #  request=s.request
    print("ERROR READ CONFIG NOT request!")
  
  s = request.state.engine  
  project_id=request.state.project['project_id']
  
  # form объявляется до ветки проекта: админка работает без project_id,
  # и при project_id=None локальный конфиг не загружается
  form=False
  errors=[]
  
  # попытка загрузки локального конфига
  if project_id:
    [form,errors]=load_form_from_dir(f'./conf_projects/project_{project_id}', f'conf_projects.project_{project_id}',arg)

    if len(errors):
      return error(errors)



  response={}
  
  # это нужно для того, чтобы в конфиг не попали аргументы:
  arg["config"]=arg["config"].split('?')[0]
  
  
  # попытка загрузки локального конфига
  config_folder=exists_arg('config_folder',sysconfig)
  #print('config_folder:',config_folder, 'form: ',form)
  if not(form):
    if not(config_folder): config_folder='conf'
    print('config_folder:',config_folder)
    [form,errors]=load_form_from_dir(config_folder, config_folder,arg)

  if len(errors): return error(errors)
  
  # Если локальной папки нет -- загружаем глобальный конфиг
  if not(form):
    [form,errors]=load_form_from_dir(config_folder, config_folder,arg)
    if len(errors): return error(errors)

  # Уникальные структуры проекта (config=struct_<project_id>_<name>) хранятся в БД.
  # Только в контексте проекта (менеджер), у админки project_id=None.
  if not(form) and project_id:
    [form,errors]=await load_form_from_struct_db(request,arg)
    if len(errors): return error(errors)

  print('form: ',form)
  if not(form):
    return error([f'конфиг {arg["config"]} не найден'])
  
  form.s=s
  form.request=request
  s.form=form
  if 'after_read_form_config' in sysconfig:
      sysconfig['after_read_form_config'](s,request,form)

  # Подстановка плейсхолдера [project_id]: work_table может быть подзапросом
  # ("... where project_id=[project_id]"), filedir — "./files/project_[project_id]/...".
  # Без подстановки запрос падал с синтаксической ошибкой SQL (1064).
  if project_id:
    pid=str(project_id)
    wt=form.work_table
    if isinstance(wt,str) and '[project_id]' in wt:
      form.work_table=wt.replace('[project_id]',pid)
    for f in form.fields:
      if not isinstance(f,dict): continue
      for k in ('filedir','table'):
        v=f.get(k)
        if isinstance(v,str) and '[project_id]' in v:
          f[k]=v.replace('[project_id]',pid)

  form.config=arg['config']
  form.script=arg['script']

  if need_only_read(form): form.db=s.db_read
  else: form.db=s.db_write

  if 'R' in arg: form.R=arg['R']

  # Получаем manager-а 
  auth=sysconfig['auth']

  if not(hasattr(request.state,'manager')) or not(request.state.manager.get('login')):
    print('NO manager')
    #await session_start(s)

    print('REPEAT SESSION START: ',request.state.manager)
    #s.request.state.manager=s.manager
    
  login=request.state.manager.get('login')#s.login
  
  # form.manager содержит login
  if auth['use_roles']:

    #print('use_roles:',login)
    login=await get_cur_role(
     s,
     login=login,
     form=form
    )
    #form.manager=
    #print('USE ROLES: ',form.manager)
    # if m2:
    #   form.manager=m2
    #print('use_roles:',form.manager)

  #print('login:',login)
  if auth['use_permissions']:
      # print('USE PERMISSIONS:')
      # print('LOGIN:',login)
      # print('MANAGER:',s.request.state.manager)

      # print("\n\n\n")
      request.state.manager=await get_permissions_for(form,login)

  form.manager=request.state.manager

  # Read-only менеджер админки сайтов: форсируем режим только просмотр.
  # Ставим до default_config_attr, чтобы make_delete/make_create вывелись корректно,
  # и повторно перед return — на случай, если events/конфиг переопределили флаги.
  def _apply_manager_read_only(f):
    mgr = getattr(f, 'manager', None) or {}
    if mgr.get('read_only'):
      f.read_only = 1
      f.not_create = 1
      f.make_delete = 0
      f.make_create = 0

  _apply_manager_read_only(form)
  
  # Атрибуты по умолчанию
  if exists_arg('id',arg): form.id=arg['id']
  if exists_arg('action',arg): form.action=arg['action']
  if not form.work_table: form.work_table=arg['config']
  
  await form.run_event('permissions')

  # вызываем permissions для полей (если есть)
  for field in form.fields:
    if 'permissions' in field:
      await field['permissions'](form,field)

  # Конфиги с chpu_*: ajax-генерация ЧПУ в карточке (field.frontend.ajax →
  # POST /ajax/<config>/in_ext_url), см. lib/CRM/chpu.py::setup_chpu_ajax.
  from lib.CRM.chpu import setup_chpu_ajax
  setup_chpu_ajax(form)

  form.default_config_attr(arg)
  form.set_orig_types()
  
  # Перенёс из routes.edit_form.process_edit_form.py

  await form.get_values()

  await form.run_all_before_code()
  gfv = await form.get_fields_values()
  
  _apply_manager_read_only(form)
  print('REQUEST: ',form.request)
  return form



