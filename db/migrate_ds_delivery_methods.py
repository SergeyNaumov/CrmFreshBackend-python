# Миграция: справочник «Способы доставки» (ds_delivery_methods).
#
#   export config=config_svcms_manager
#   .venv/bin/python -m db.migrate_ds_delivery_methods
#
# Идемпотентна. Делает:
#   1. CREATE TABLE IF NOT EXISTS ds_delivery_methods
#      (название, need_address, sort, enabled по project_id).
#   2. Добавляет поля delivery_method / delivery_method_id в ds_zakaz
#      (delivery_type остаётся для совместимости старых заказов).
#   3. Заводит опцию ds_options «Способы доставки» (config ds_delivery_methods)
#      и включает её проекту 5852 (new-mastertoni.design-b2b.com).
#   4. Для старых заказов заполняет delivery_method по delivery_type.
#
# Пустой справочник не заполняем: движок сам отдаёт дефолтные способы
# «Доставка / Курьер / Транспортная компания» (DEFAULT_DELIVERY_METHODS).

import asyncio

from db import FreshDB
from config import config

PROJECT_ID = 5852

DDL_DELIVERY = '''
CREATE TABLE IF NOT EXISTS `ds_delivery_methods` (
  `id` int unsigned NOT NULL AUTO_INCREMENT,
  `project_id` int unsigned NOT NULL DEFAULT 0,
  `header` varchar(255) NOT NULL DEFAULT '',
  `need_address` tinyint(1) NOT NULL DEFAULT 1,
  `sort` int(11) NOT NULL DEFAULT 0,
  `enabled` tinyint(1) NOT NULL DEFAULT 1,
  PRIMARY KEY (`id`),
  KEY `project_id` (`project_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
'''

OPTION = dict(
  header='Способы доставки', name='delivery_methods', sort=205,
  tool='admin-table', type='vue', config='ds_delivery_methods',
  icon='fa fa-truck', parent_id=20,
)


async def _column_exists(db, table, column):
  row = await db.query(
    query='SELECT COUNT(*) c FROM information_schema.columns '
          'WHERE table_schema=DATABASE() AND table_name=%s AND column_name=%s',
    values=[table, column], onevalue=1, errors=[],
  ) or 0
  return int(row) > 0


async def main():
  db = FreshDB(config['connects']['crm_write'])
  await db.create_pool()

  # 1. Таблица способов доставки
  await db.query(query=DDL_DELIVERY, values=[], errors=[])

  # 2. Поля способа получения в заказе
  if not await _column_exists(db, 'ds_zakaz', 'delivery_method'):
    await db.query(
      query="ALTER TABLE `ds_zakaz` ADD COLUMN `delivery_method` "
            "varchar(255) NOT NULL DEFAULT '' AFTER `delivery_type`",
      values=[], errors=[],
    )
  if not await _column_exists(db, 'ds_zakaz', 'delivery_method_id'):
    await db.query(
      query="ALTER TABLE `ds_zakaz` ADD COLUMN `delivery_method_id` "
            "int unsigned NULL DEFAULT NULL AFTER `delivery_method`",
      values=[], errors=[],
    )

  # 3. Опция в ds_options + включение проекту 5852
  opt = await db.query(
    query='SELECT id FROM ds_options WHERE config=%s',
    values=[OPTION['config']], onerow=1, errors=[],
  )
  if opt:
    option_id = int(opt['id'])
    await db.query(
      query='UPDATE ds_options SET header=%s, name=%s, sort=%s, tool=%s, '
            'type=%s, is_menu=1, icon=%s, parent_id=%s WHERE id=%s',
      values=[OPTION['header'], OPTION['name'], OPTION['sort'],
              OPTION['tool'], OPTION['type'], OPTION['icon'],
              OPTION['parent_id'], option_id],
      errors=[],
    )
  else:
    await db.query(
      query='INSERT INTO ds_options '
            '(header, name, sort, icon, tool, type, config, is_menu, parent_id, note) '
            'VALUES (%s, %s, %s, %s, %s, %s, %s, 1, %s, %s)',
      values=[OPTION['header'], OPTION['name'], OPTION['sort'],
              OPTION['icon'], OPTION['tool'], OPTION['type'],
              OPTION['config'], OPTION['parent_id'],
              'Способы получения заказа в корзине и форме «Заказ в 1 клик»'],
      errors=[],
    )
    option_id = int(await db.query(
      query='SELECT id FROM ds_options WHERE config=%s',
      values=[OPTION['config']], onevalue=1, errors=[],
    ))

  await db.query(
    query='INSERT IGNORE INTO ds_options_project(project_id, option_id) '
          'VALUES(%s, %s)',
    values=[PROJECT_ID, option_id], errors=[],
  )

  # 4. Backfill старых заказов: delivery_type 1/2 -> delivery_method
  await db.query(
    query="UPDATE ds_zakaz SET delivery_method=CASE delivery_type "
          "WHEN 1 THEN 'Самовывоз' WHEN 2 THEN 'Курьер' ELSE delivery_method END "
          "WHERE delivery_method=''",
    values=[], errors=[],
  )

  await db.close_pool()
  if db.error_str:
    raise SystemExit(f'ds_delivery_methods: {db.error_str}')
  print('ds_delivery_methods: ok')


if __name__ == '__main__':
  asyncio.run(main())
