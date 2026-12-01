# Миграция: редактируемые блоки страницы услуги и фотогалерея услуги.
#
#   export config=config_svcms_manager
#   .venv/bin/python -m db.migrate_ds_service_sections
#
# Идемпотентна. Добавляет в ds_service недостающие поля и создаёт
# ds_service_galery (фото привязаны к конкретной услуге).
#
# Что входит/этапы/сроки/стоимость/гарантия редактируются в карточке услуги
# (conf/ds_service/__init__.py), галерея — там же через 1_to_m.

import asyncio

from config import config
from db.freshdb import FreshDB

TEXT_COLUMNS = (
    ('what_included', 'text NULL'),
    ('stages', 'text NULL'),
    ('terms', 'text NULL'),
    ('cost_terms', 'text NULL'),
    ('warranty', 'text NULL'),
)


async def main():
  db = FreshDB(config['connects']['crm_write'])
  await db.create_pool()

  rows = await db.query(
    query='SELECT column_name AS col FROM information_schema.columns '
          'WHERE table_schema=DATABASE() AND table_name=%s',
    values=['ds_service'], errors=[],
  ) or []
  existing = {str(r['col']).lower() for r in rows}
  for name, ddl in TEXT_COLUMNS:
    if name not in existing:
      await db.query(
        query='ALTER TABLE `ds_service` ADD COLUMN `%s` %s' % (name, ddl),
        values=[], errors=[],
      )
  if 'price' not in existing:
    await db.query(
      query='ALTER TABLE `ds_service` ADD COLUMN `price` int(10) unsigned NOT NULL DEFAULT 0',
      values=[], errors=[],
    )

  await db.query(
    query='CREATE TABLE IF NOT EXISTS `ds_service_galery` ('
          '`id` int(10) unsigned NOT NULL AUTO_INCREMENT,'
          '`project_id` int(10) unsigned NOT NULL DEFAULT 0,'
          '`service_id` int(10) unsigned NOT NULL,'
          "`header` varchar(255) NOT NULL DEFAULT '',"
          "`photo` varchar(255) NOT NULL DEFAULT '',"
          '`sort` int(11) NOT NULL DEFAULT 0,'
          '`enabled` tinyint(1) NOT NULL DEFAULT 1,'
          'PRIMARY KEY (`id`),'
          'KEY `service_galery_project` (`project_id`,`sort`),'
          'KEY `service_galery_service` (`service_id`,`sort`),'
          'KEY `service_galery_service_enabled` (`service_id`,`enabled`),'
          'CONSTRAINT `fk_ds_service_galery_service` FOREIGN KEY (`service_id`) '
          'REFERENCES `ds_service` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,'
          'CONSTRAINT `fk_ds_service_galery_project` FOREIGN KEY (`project_id`) '
          'REFERENCES `project` (`project_id`) ON DELETE CASCADE ON UPDATE CASCADE'
          ') ENGINE=InnoDB DEFAULT CHARSET=utf8mb4',
    values=[], errors=[],
  )

  await db.close_pool()
  if db.error_str:
    raise SystemExit(f'migrate_ds_service_sections: {db.error_str}')
  print('migrate_ds_service_sections: ok (ds_service sections + ds_service_galery готовы)')


if __name__ == '__main__':
  asyncio.run(main())
