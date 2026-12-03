# Автотесты дипломного проекта YouGile

Сценарии API-001–API-007 проверяют проекты и задачи на учебной доске Task Management проекта QA Diploma Project. Для тестов создания и перемещения нужны колонки To Do и In Progress. Тесты удаляют созданные ими задачи после проверки.

В каталоге проекта установите зависимости командой `python -m pip install -r requirements.txt`. Передайте ключ учебного аккаунта через локальную переменную окружения `YOUGILE_API_KEY`. При необходимости задайте адрес учебного API через `YOUGILE_BASE_URL`.

Запуск с результатами Allure: `python -m pytest -m api -v --alluredir=allure-results`. Просмотр отчёта при установленном Allure CLI: `allure serve allure-results`. Без ключа выполняется только API-006, остальные проверки получают статус skipped.

## UI-тесты

UI-001–UI-006 выполняются в Google Chrome через Selenium. На учебной доске нужны колонки To Do, In Progress и Done. Каждый сценарий создаёт собственную карточку с уникальным названием и удаляет её после проверки.

Для первого входа откройте в PowerShell отдельный профиль Chrome:

```powershell
$profileDir = Join-Path $env:LOCALAPPDATA 'YouGileDiploma\ChromeProfile'
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" "--user-data-dir=$profileDir" 'https://ru.yougile.com/team/ec26751e144e/QA-Diploma-Project/Task-Management'
```

Войдите в YouGile, откройте учебную доску и закройте окно этого профиля перед запуском Pytest. Selenium использует сохранённый вход. При необходимости укажите другой тестовый профиль через `YOUGILE_UI_PROFILE`, адрес учебной доски — через `YOUGILE_BOARD_URL`.

В терминале VS Code из каталога проекта:

```powershell
.\.venv\Scripts\python.exe -m pytest -m ui -v --alluredir=allure-results/ui-run
```

Просмотр этого прогона при установленном Allure CLI: `allure serve allure-results/ui-run`. Для общего прогона передайте API-ключ через окружение и запустите `python -m pytest -v --alluredir=allure-results/full-run` в активном виртуальном окружении.

[Тест-план в Yonote](https://e-s-dubrovina.yonote.ru/doc/abcfe83a-acda-48a3-bda9-15cdb96aa447)
## Первый запуск на другом компьютере (Windows)
Установите Python 3.12 и Google Chrome. Откройте распакованную папку с pytest.ini в VS Code, затем терминал PowerShell. Выполните команды:
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:YOUGILE_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'Ключ YouGile' -AsSecureString)).Password
```
Для UI выполните однократный вход по инструкции выше. Затем в том же терминале запустите все 13 тестов:
```powershell
.\.venv\Scripts\python.exe -m pytest -v --alluredir=allure-results/full-run
```
