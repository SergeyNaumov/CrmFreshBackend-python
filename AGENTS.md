# AGENTS.md — CrmFreshBackend-python-async

Асинхронный JSON-бэкенд CRM на FastAPI (Python 3.12, `.venv`). Фронт — отдельное
Vue 3 приложение (`~/projects/MY/CrmFreshFront`). Текущая ветка — `async`.
Подробности — в `agent-doc/` (читай только нужный файл, не весь проект).

## Железные правила (действуют всегда)

- Запуск **только из корня репозитория** (`.venv/bin/uvicorn`), иначе сломается
  debug-обход авторизации: `lib/engine.py:9` захватывает `os.getcwd()`.
- Состояние запроса — только `request.state.engine` (`s`). **Никогда**
  `from lib.engine import s` и `form.s` (есть `form.request.state.engine`) —
  это небезопасный module-level глобал.
- Все хуки и обращения к БД — `async` (`await`). Sync-хук → `TypeError` → 500.
- `read_config` вызывается **только с `await` и `request=`**; при ошибке
  возвращает объект `error`, а не `Form`.
- Ошибки не передаются HTTP-кодом: ответ всегда `200`, неуспех — `success: 0`
  и непустой `errors`.
- Отступ **2 пробела**, комментарии и пользовательские строки — на русском.
- Не менять `AGENTS.md` и `agent-doc/` без просьбы; правки минимальны.

## Навигация по документации

| Файл | Когда читать |
|---|---|
| `agent-doc/00-overview.md` | общая карта папок, стек, мёртвый код, структура `configs/` и `conf_projects/` |
| `agent-doc/01-run-config.md` | запуск, env `config`, ключи `config_*.py`, debug-обход авторизации |
| `agent-doc/02-engine.md` | контракт `Engine`, `request.state`, cookies, заголовки, middleware |
| `agent-doc/03-forms.md` | `read_config`, схема `form`, события (`events.py`, `events_for_fields.py`) |
| `agent-doc/04-db.md` | `FreshDB`, `get_db`, сборка SQL, `exists_arg`, `out_error`, `func:` |
| `agent-doc/05-routes-map.md` | полная таблица всех роутов: префиксы, эндпоинты, назначение |
| `agent-doc/06-response-contract.md` | конверт ответа, типовой хендлер, правила ошибок |
| `agent-doc/07-core-routes.md` | детали ключевых роутов (`edit_form`, `get_result`, docpack, wysiwyg, ...) |
| `agent-doc/08-auth-cors-cookies.md` | логин/сессии, CORS, cookies, кросс-доменный логин |
| `agent-doc/09-svcms-manager.md` | **основной деплой**: контракт `request.state`, проект 5830, async-правила |
| `agent-doc/10-known-issues.md` | известные дефекты и «мёртвый код» — не чинить без нужды |
| `agent-doc/11-conventions-security.md` | соглашения кода и заметки по безопасности |
| `agent-doc/12-configs.md` | как составлять конфиги-инструменты: `form`, поля, события, добавление инструмента |
| `agent-doc/13-field-types.md` | типы полей и матрица обработки (`get-filters`/WHERE/edit-form/result/save), `filter_extend_*` |
| `agent-doc/14-frontend-contract.md` | контракт с фронтом (`~/projects/MY/CrmFreshFront`): меню, AdminTable/AdminTree/EditForm, type→компонент |
| `agent-doc/15-svcms-admin.md` | панель `config_svcms_admin`: авторизация `admin*`, `admin_menu_new`, контроллер меню, конфиги |

Как искать: задача про конкретный роут → `05-routes-map.md` → при необходимости
`07-core-routes.md`; задача про формы/поля → `03-forms.md`, `12-configs.md`,
`13-field-types.md`; про фронт → `14-frontend-contract.md`; про деплой
svcms_manager → `09-svcms-manager.md`; про админку `config_svcms_admin` →
`15-svcms-admin.md`.

## Документация (HTML)

`docs-developer/` (markdown) собирается в статические страницы `docs-html/`
(MkDocs + Material):

```bash
.venv/bin/pip install -r requirements-docs.txt   # один раз
./build_docs.sh                                   # → docs-html/index.html
.venv/bin/mkdocs serve                            # предпросмотр с поиском
```

## Быстрый запуск

```bash
export config=config_svcms_manager && .venv/bin/uvicorn --reload --port=5000 --workers 1 main:app
```

Основной скрипт — `start/svcms_manager.sh`. Без env `config` приложение не
поднимется (`config.py` делает `quit()` на импорте). Тестов нет — проверка через
реальный uvicorn и `curl`.

## Инструкции для агентов

- Планирование (plan), исследование (explore), архитектура — локальная модель
  `openai/r1-coder` (endpoint `http://localhost:11434/v1`).
- Написание кода и мелкий багфикс — образ `rafw007/ornith-claude-coder:latest`.

## Output Language

- Output in Russian
- Generate all explanations, comments, and plans in Russian

<!-- ssh-safety:start -->
## SSH и SSHFS: правила безопасного подключения (обязательно)

Серверы (`stg_w01`, `stg_w02`, `web01`, `spider` и др.) защищены от перебора:
**≥4 новых TCP-подключений на SSH-порт за 60 секунд → DROP нашего IP на 60 с**
(`iptables recent`). Один таймаут SYN уже даёт 4 ретрансляции, а каждая новая
попытка продлевает бан — из-за этого «виснут» и SSH, и маунты.

- **Никогда не использовать `ssh -S none`, `-o ControlMaster=no`, `-o ControlPath=none`**
  для агентских/интерактивных `ssh`, `scp`, `rsync`. В `~/.ssh/config` уже настроен
  общий сокет `Host *` (`ControlMaster auto`, `ControlPath ~/.ssh/cm/%C`,
  `ControlPersist 10m`) — все вызовы должны идти через один мастер-сокет.
- **Подключаться по алиасам из `~/.ssh/config`** (`ssh stg_w01`, `ssh stg_w02`,
  `ssh web01.trade.su`, `ssh spider`), а не перебирать IP/порты вручную.
- **Строго последовательно, без параллельных `ssh`/`scp`/`rsync`.** Объединять
  проверки в один вызов (`ssh <alias> 'bash -s' < script.sh` или `cmd1; cmd2`).
  Не открывать фоновые/интерактивные SSH-сессии и циклы переподключения.
- **При `Connection timed out` / `Connection reset by peer` — СТОП, не ретраить.**
  Подождать ≥130 с без единой попытки подключения (иначе бан продлевается).
  Диагностика — через jump-хост `ssh -J web01.trade.su <alias>` (другой IP).
- **SSHFS — только через `sshfs-monitor`.** Не запускать `sshfs` вручную и не делать
  `pkill sshfs` / `fusermount -u`: используй `sshfsctl status|mount|remount <имя>`
  (или `curl -X POST 127.0.0.1:8000/connections/<имя>/remount`). Массовый `grep`/`find`
  по сотням каталогов запускать на сервере одним SSH-вызовом, а не по SSHFS.
<!-- ssh-safety:end -->
