from lib.all_configs import read_config
from lib.core import exists_arg, random_filename

import re 
async def form_update_or_insert(form):

    if form.read_only:
      form.errors.append('Вам запрещено сохранять изменения')
    else:
      if form.action=='update':
          await form.run_event('before_update')
      if form.action=='insert':
          await form.run_event('before_insert')
      if form.action in ('insert','update'):
          await form.run_event('before_save')
      
      if not len(form.errors):
        await form.save()

    return {
      'success':form.success(),
      'errors':form.errors,
      'log':form.log,
      'id':form.id
    }

async def process_edit_form(**arg):
  action=arg['action']
  config=arg['config']
  R=arg['R']
  
  values=[]
  if 'values' in R:
    values=R['values']
  if 'id' not in arg: arg['id']=''
  
  form = await read_config(
    request=arg['request'],
    action=action,
    config=config,
    id=arg['id'],
    R=R,
    values=values,
    script='edit_form'
  )
  if hasattr(form, 'response') and form.response:
    return form.response
  
  if len(form.errors): return {'success':False,'errors':form.errors}

  need_fields=[]
  
  for f in form.fields:

    if not('orig_type' in f) or not re.search(r'^filter_extend_',f['orig_type']):
      need_fields.append(f)

  form.fields=need_fields



  
  #print("\nField:\n",field)
  #if len(form.errors): return form
  
  if form.not_create and form.action in ['insert','new']:
    form.read_only=1
  
  if form.action == 'insert' and form.not_create:
    form.errors.append('Вам запрещено создавать новые записи')
  
  #form.set_orig_types() # уже есть в all_configs.read_config
  
  # Перенёс в .lib.all_configs.read_form
  #form.run_event('permissions')
  
  #form.get_values()
  #form.run_all_before_code()
  
  if form.action in ['update','insert']:
    form.new_values=values
    form.check() # проверяем все поля в new_values
    return await form_update_or_insert(form)
  
  elif form.action == 'delete_file':
    if form.read_only:
      return {'success':False,'errors':['Вам запрещено удалять файлы']}
    return await form.DeleteFile()
  
  elif form.action == 'upload_file':
    if form.read_only:
      return {'success':False,'errors':['Вам запрещено загружать файлы']}
    return await form.UploadFile()
    
  else:
    if form.action in ['new','edit']:
      if len(form.errors): form.read_only=1
    
    
    await form.edit_form_process_fields()

    return {
      'action':form.action,
      'title':form.title,
      'success':form.success(),
      'errors':form.errors,
      'fields':form.fields,
      'id':form.id,
      'log':form.log,
      'read_only':form.read_only,
      'wide_form':(hasattr(form, 'wide_form') and form.wide_form),
      'cols':form.cols,
      'tabs':form.tabs,
      'config':form.config,
      'javascript':exists_arg('edit_form',form.javascript),
      'javascript_static':exists_arg('edit_form_static',form.javascript),
      'redirect':(hasattr(form, 'redirect') and form.redirect),
    }
