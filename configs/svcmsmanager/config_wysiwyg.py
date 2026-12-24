
def get_options():

    return {
            #'selector':f'#{name}.mce',
            'content_css': 'https://design-b2b.com/templates/2023/digitalstrateg.ru/css/styles.css',
            # В iframe TinyMCE грузится старый CSS шаблона (content_css): он
            # снимает маркеры списков (li{list-style:none; background:mark.svg})
            # и не стилизует теги h1–h6. content_style идёт после content_css:
            # возвращаем маркеры (включая inline list-style-type из редактора:
            # circle/square/lower-alpha/...), отступы и типографику заголовков
            # как на сайте конструктора (тема + токены _tokens-base).
            # Размеры в px: в iframe content_css задаёт html{font-size:62.5%}.
            'content_style': (
                '.mce-content-body li{list-style:inherit;background:none;padding-left:0;margin-bottom:4px;}'
                '.mce-content-body ul,.mce-content-body ol{margin:0 0 16px;padding:0 0 0 24px;}'
                '.mce-content-body ul{list-style-type:disc;}'
                '.mce-content-body ol{list-style-type:decimal;}'
                '.mce-content-body ul ul{list-style-type:circle;}'
                '.mce-content-body ul ul ul{list-style-type:square;}'
                '.mce-content-body h1,.mce-content-body h2,.mce-content-body h3,'
                '.mce-content-body h4,.mce-content-body h5,.mce-content-body h6'
                '{font-weight:700;line-height:1.3;margin:32px 0 12px;}'
                '.mce-content-body h1{font-size:43px;}'
                '.mce-content-body h2{font-size:34px;}'
                '.mce-content-body h3{font-size:22px;}'
                '.mce-content-body h4{font-size:18px;}'
                '.mce-content-body h5{font-size:16px;}'
                '.mce-content-body h6{font-size:14px;}'
                '.mce-content-body h1:first-child,.mce-content-body h2:first-child,'
                '.mce-content-body h3:first-child,.mce-content-body h4:first-child,'
                '.mce-content-body h5:first-child,.mce-content-body h6:first-child{margin-top:0;}'
                '.mce-content-body pre{margin:0 0 16px;padding:12px 16px;background:#f5f7fa;border-radius:4px;'
                'overflow-x:auto;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:14px;white-space:pre-wrap;}'
            ),
            'browser_spellcheck': True,
            'relative_urls' : False,

            'plugins': [
                "advlist autolink autosave link image lists charmap print preview hr anchor pagebreak ", # spellchecker
                "searchreplace wordcount visualblocks visualchars code fullscreen insertdatetime media nonbreaking",
                "table  directionality emoticons template  paste  textpattern"
            ], 
            'menubar': False,
            'toolbar1': "formatselect fontselect fontsizeselect | bold italic underline strikethrough | alignleft aligncenter alignright alignjustify ", # styleselect
            'toolbar2': "cut copy paste |  bullist numlist | outdent indent blockquote | undo redo | link unlink anchor image media code |  forecolor backcolor", # searchreplace insertdatetime preview |
            'toolbar3': "table | hr removeformat | subscript superscript | charmap emoticons | print fullscreen | visualchars visualblocks nonbreaking  pagebreak", #  ltr rtl | spellchecker |  restoredraft
            'language': 'ru',
            'advlist_number_styles': "lower-alpha",
            'height': 500,
            
            'paste_data_images': True,
            'image_advtab': True,
            'extended_valid_elements': '@[itemscope|itemprop|itemtype|itemref|content],img[*],time[*],div[*|class|data-resultsUrl|data-newWindow|data-queryParameterName],span[*],strong[*],td[*],tr[*],p[*],small[*],a[*|download],ul[*],li[*],em[*],script[type|src],article[*],header[*],meta[itemprop|itemtype|itemref|itemscope|content],iframe[src|style|width|height|scrolling|marginwidth|marginheight|frameborder|allowfullscreen],object[width|height|classid|codebase|embed|param],param[name|value],embed[param|src|type|width|height|flashvars|wmode],a[*]',
            'valid_children': '+a[div|p|img|span  ]'
    }

# модификация опций в случае необходимости (например для определённого поля или определённого проекта)
async def options_modify(form,field_name):
    options=get_options()
    project_id=form.request.state.project['project_id']

    templates=await form.db.query(
      query=f'''SELECT title, description, concat("/wysiwyg/load-template/",%s,"/",%s,"/",id) url FROM wysiwyg_template WHERE project_id=%s order by sort''',
      values=[form.config,field_name, project_id],
      errors=form.errors
    ) or []

    if len(templates):
      options['templates']=templates
      # добавляем в визивиг кнопку "шаблоны"
      options['toolbar2']+='| template '
    
    return options

# выводим шаблон
async def out_template(form,field_name,template_id):
   project_id=form.request.state.project['project_id']
   return await form.db.query(
       query="SELECT body FROM wysiwyg_template WHERE project_id=%s and id=%s",
       values=[project_id,template_id],
       onevalue=1
   )
   

config_wysiwyg={
    'get_options':get_options,
    'options_modify':options_modify,
    'out_template':out_template,
}