# YouGile — дипломный QA-проект

Дипломный учебный проект по тестированию YouGile (Skypro). Я разработала 13 автотестов на Python: 7 для REST API и 6 для веб-интерфейса.

- **API-тесты** проверяют получение списка проектов, создание, чтение, редактирование и перемещение задач, а также обработку запросов без токена и с неизвестным ID задачи.
- **UI-тесты** проверяют создание карточек, редактирование названий и описаний, а также перемещение карточек между колонками.

**Стек:** Python, Pytest, Requests, Selenium WebDriver, Allure.

[Тест-план в Yonote](https://e-s-dubrovina.yonote.ru/doc/abcfe83a-acda-48a3-bda9-15cdb96aa447)

## Результаты тестирования

| Показатель | Результат |
| --- | --- |
| API-автотесты | 7 из 7 |
| UI-автотесты | 6 из 6 |
| Всего | 13 из 13 |
| Длительность | 1 минута 18 секунд |

Результаты сохранённого дипломного прогона от 4 декабря 2026 года, а не нового запуска.

- [Публичный отчёт Allure](https://dubrovina23.github.io/yougile-diploma-qa/)
- [Описание публикации и отдельного API-прогона](PUBLIC-REPORT.md)

## Ручное тестирование

В рамках диплома также проводилось ручное тестирование и проверка клавиатурной доступности. Выявлен дефект доступности при управлении интерфейсом с клавиатуры. Успешный прогон автотестов не означает отсутствия дефектов во всём продукте.

## Структура проекта

- `tests/api/` — API-тесты и фикстуры.
- `tests/ui/` — UI-тесты и настройки браузера.
- `pages/` — Page Object.
- `ci/` — материалы для публикации отчёта.
- `requirements.txt` — зависимости.

## Подготовка к запуску на Windows

Для настройки по инструкции нужен Python 3.12. Для UI-тестов также нужен Google Chrome.

Откройте папку проекта с файлом `pytest.ini` в VS Code и выполните в терминале PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Если окружение `.venv` уже создано, достаточно установить зависимости.

## Запуск API-тестов

Сценарии API-001–API-007 работают с учебной доской **Task Management** проекта **QA Diploma Project**. Для создания и перемещения задач нужны колонки `To Do` и `In Progress`. Тесты удаляют созданные ими задачи после проверки.

Введите API-ключ учебного аккаунта в терминале. Ввод будет скрыт, а переменная будет доступна в текущей сессии PowerShell.

```powershell
$env:YOUGILE_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'Ключ YouGile' -AsSecureString)).Password
```

При необходимости задайте адрес учебного API через переменную `YOUGILE_BASE_URL`. Без ключа выполняется только API-006, остальные API-тесты пропускаются.

Запустите тесты в том же терминале:

```powershell
.\.venv\Scripts\python.exe -m pytest -m api -v --alluredir=allure-results/api-run
```

## Запуск UI-тестов

Сценарии UI-001–UI-006 выполняются в Google Chrome через Selenium. На учебной доске нужны колонки `To Do`, `In Progress` и `Done`. Каждый сценарий создаёт карточку с уникальным названием и удаляет её после проверки.

Создайте собственную разрешённую учебную доску с указанными выше названиями проекта, доски и колонок. Перед первым запуском задайте её URL и откройте её в отдельном профиле Chrome:

```powershell
$profileDir = Join-Path $env:LOCALAPPDATA 'YouGileDiploma\ChromeProfile'
$env:YOUGILE_BOARD_URL = Read-Host 'URL вашей учебной доски YouGile'
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" "--user-data-dir=$profileDir" $env:YOUGILE_BOARD_URL
```

Войдите в YouGile, откройте учебную доску и закройте окно этого профиля перед запуском тестов. Selenium использует сохранённый вход. При необходимости укажите другой профиль через `YOUGILE_UI_PROFILE` или адрес учебной доски через `YOUGILE_BOARD_URL`.

```powershell
.\.venv\Scripts\python.exe -m pytest -m ui -v --alluredir=allure-results/ui-run
```

## Запуск всех тестов и отчёт Allure

После настройки ключа и профиля Chrome запустите все 13 сценариев в терминале, где задан ключ:

```powershell
.\.venv\Scripts\python.exe -m pytest -v --alluredir=allure-results/full-run
```

Если установлен Allure CLI, откройте отчёт полного прогона:

```powershell
allure serve allure-results/full-run
```

Для отдельного прогона укажите каталог `allure-results/api-run` или `allure-results/ui-run`.
