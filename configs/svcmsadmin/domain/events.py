"""События формы domain: отметки для инкрементальной генерации bind/nginx.

sync.pl (admin2/tools/sync) читает domain_last_change и перегенерирует только
изменённые зоны/конфиги. Здесь отмечаем создание/изменение/удаление домена.
"""

from lib.domain_sync_mark import mark_domain_change, mark_domain_name_dirty


def _domain_name(form):
  values = getattr(form, 'values', None) or {}
  return str(values.get('domain') or '').strip()


async def remember_old_domain(form):
  """before_update/before_delete: запоминаем имя до сохранения/удаления."""
  form.sync_old_domain = ''
  if not form.id:
    return
  name = _domain_name(form)
  if not name:
    row = await form.db.query(
      query='SELECT domain FROM domain WHERE domain_id=%s',
      values=[form.id],
      onerow=1,
      errors=[],
    )
    name = str((row or {}).get('domain') or '').strip()
  form.sync_old_domain = name


async def after_insert(form):
  await mark_domain_change(form.db, form.id)


async def after_update(form):
  old = str(getattr(form, 'sync_old_domain', '') or '').strip()
  new_values = getattr(form, 'new_values', None) or {}
  new = str(new_values.get('domain') or '').strip()
  if not new:
    new = _domain_name(form)
  if old and new and old.lower() != new.lower():
    await mark_domain_name_dirty(form.db, form.id, old)
  await mark_domain_change(form.db, form.id)


async def after_delete(form):
  old = str(getattr(form, 'sync_old_domain', '') or '').strip()
  if not old:
    old = _domain_name(form)
  await mark_domain_name_dirty(form.db, form.id, old)


events = {
  'before_update': remember_old_domain,
  'before_delete': remember_old_domain,
  'after_insert': after_insert,
  'after_update': after_update,
  'after_delete': after_delete,
}
