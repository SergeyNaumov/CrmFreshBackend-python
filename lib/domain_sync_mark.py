"""Отметки изменений домена для инкрементальной перегенерации bind/nginx.

Используется админкой (FastAPI) на stg_w01: cron-скрипт
/var/www/sv-cms/htdocs/admin2/tools/sync/sync.pl читает domain_last_change,
перегенерирует только изменённые зоны/конфиги и двигает last_generate.

Важно: отметка должна строго расти. Иначе два изменения в одну секунду дают
одинаковый last_change, и сравнение last_change > last_generate теряет второе.
"""

import re


_DOMAIN_RE = re.compile(r'^[a-z0-9.\-]+$')


async def mark_domain_change(db, domain_id):
  """Помечает домен как изменённый (upsert в domain_last_change)."""
  try:
    domain_id = int(domain_id or 0)
  except (TypeError, ValueError):
    return
  if domain_id <= 0:
    return
  await db.query(
    query=(
      'INSERT INTO domain_last_change(domain_id,last_change) VALUES(%s,NOW()) '
      'ON DUPLICATE KEY UPDATE last_change='
      'IF(last_change>=NOW(),DATE_ADD(last_change,INTERVAL 1 SECOND),NOW())'
    ),
    values=[domain_id],
    errors=[],
  )


async def mark_domain_name_dirty(db, domain_id, domain_name):
  """Запоминает старое имя домена (rename/delete) для удаления старых файлов.

  Таблица domain_dirty_name без FK: строка должна пережить удаление domain
  (каскад иначе удалил бы и её).
  """
  name = (domain_name or '').strip().lower()
  if not name or not _DOMAIN_RE.match(name):
    return
  try:
    domain_id = int(domain_id or 0)
  except (TypeError, ValueError):
    return
  if domain_id <= 0:
    return
  await db.query(
    query=(
      'INSERT INTO domain_dirty_name(domain_id,domain) VALUES(%s,%s) '
      'ON DUPLICATE KEY UPDATE created_at=NOW()'
    ),
    values=[domain_id, name],
    errors=[],
  )
