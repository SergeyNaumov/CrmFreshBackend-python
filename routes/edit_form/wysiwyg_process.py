from lib.all_configs import read_config
import shutil, os, re
#import os
#import re
def check_path(path,errors):
    if not (path.startswith('/')):
        errors.append('Wrong parametr path!')

def get_file_list(**arg):
    error=''
    manager=arg['form'].request.state.manager
    res_dirs=[]
    res_files=[]
    res=[]
    if not len(arg):
        return
    form=arg['form']
    path=arg['path']
    
    path_directory=manager['files_dir']+path

    # если нет директории -- создаём её
    if not os.path.isdir(manager['files_dir']+path):
      dirname=manager['files_dir']
      if path != '/':
        dirname+=path

      if os.path.isfile(dirname):
        error=f'Ошибка wysiwyg: {dirname} -- это файл (а должна быть директория), обратитесь к разработчику'
        return res,error
      else:
        os.makedirs(manager['files_dir']+path, exist_ok=True)
        #os.mkdirs(manager['files_dir']+path)


    #print('path_directory:',path_directory)
    _list=sorted(os.listdir(path_directory))

    for l in _list:
        
        if(os.path.isdir(path_directory+'/'+l)):
            res_dirs.append({'name':l,'type':'dir'})
        else:
            res_files.append({'name':l,'type':''})
    #return [list(res_dirs),list(res_files)]
    for f in res_dirs: res.append(f)
    for f in res_files: res.append(f)
    #['file1.png','file2.png','file3.png']
    return res,error

async def wysiwyg_process(**arg):
  #print('wysiwyg_process - реализовать')
  config=arg['config']
  field_name=arg['field_name']
  errors=[]
  R={}

  if 'R' in arg:
    R=arg['R']
  
  action=''
  if 'action' in R:
    action=R['action']
  
  if 'action' in arg:
    action=arg['action']
  path=''
  
  if 'path' in R:
    path=R['path']
  elif 'path' in arg:
    path=arg['path']
  
  id=''
  if 'id' in arg:
    id=arg['id']
  if 'id' in R:
    id=R['id']
  if 'config' in R:
    config=R['config']
  form = await read_config(
    request=arg['request'],
    action=action,
    config=config,
    id=id,
    #values=values,
    script='wysiwyg'
  )
  # manager берём только из request.state.manager: form.manager -- костыль,
  # при параллельных запросах значение может перепутаться
  manager=form.request.state.manager
  check_path(path,errors)
  #print('action:',action,' errors:',errors,'path: ',path)
  if not len(errors):
    if action in ('create_folder','delete','upload') and getattr(form,'read_only',0):
        return {'success':0,'errors':['Вам запрещено вносить изменения']}
    if action == 'file_list':
        file_list,error=get_file_list(path=path,errors=errors,form=form)
        #print('file_list:',file_list)
        if error:
          errors.append(error)
        
        return {
            'success':form.success(),
            'errors':errors,
            'file_list':file_list,
            'files_dir_web':manager['files_dir_web']
        }

    elif action=='create_folder':
        new_folder_name=R['new_folder_name']
        if re.match(r'^[a-zA-Z0-9\.\-_]+$',new_folder_name):
            try:
                print('files_dir:',manager['files_dir'])
                print('path:',path)
                print('new_folder_name:',new_folder_name)

                os.mkdir(manager['files_dir']+path+'/'+new_folder_name)
            except FileExistsError:
                errors.append('уже существует файл или папка с таким именем')
        else:
            errors.append('недопустимые символы в названии папки')
        
        return {
            'success':(not len(errors)),
            'errors':errors,
        }


    elif action=='delete':
        name=''
        if 'name' in R and R['name']:
            name=R['name']
            if re.match(r'\/',name):
                errors.append('ошибка, странный параметр name')
            else:
                obj_path=manager['files_dir']+path+name

                if os.path.isdir(obj_path):
                    os.rmdir(obj_path)
                elif os.path.exists(obj_path):
                    os.remove(obj_path)

                file_list,error=get_file_list(path=path,errors=errors,form=form)
                if error:
                  errors.append(error)
                return {
                    'success':(1,0)[len(errors)],
                    'errors':errors,
                    'file_list':file_list,
                    'files_dir_web':manager['files_dir_web']
                }
        else:
            errors.append('не указан параметр name')

    elif action=='upload':
        file=arg['file']

        # Имя файла от клиента — только basename (traversal через
        # `filename="../..."` давал запись вне files_dir, подтверждено).
        safe_name=os.path.basename(str(file.filename or '')).lstrip('.')
        if not safe_name:
            errors.append('некорректное имя файла')
            return {'success':0,'errors':errors}
        full_path=f"{manager['files_dir']}/{safe_name}"
        if arg['path']:
            P= path[:0] + path[(0+1):] # удаляем начальный слэш
            # path — только внутри files_dir: без traversal после normpath
            base=os.path.realpath(manager['files_dir'])
            full_path=os.path.normpath(os.path.join(base, P, safe_name))
            if os.path.commonpath([base, full_path]) != base:
                errors.append('недопустимый путь')
                return {'success':0,'errors':errors}
        #print('upload_to:',full_path)
        with open(full_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        file_list,error=get_file_list(path=path,errors=errors,form=form)
        if error:
          errors.append(error)
        return {
            'success':(1,0)[len(errors)],
            'errors':errors,
            'file_list':file_list,
        }
    else:
        errors.append('action не указан, либо не известен')

  return {'success':(1,0)[len(errors)],'errors':errors}
