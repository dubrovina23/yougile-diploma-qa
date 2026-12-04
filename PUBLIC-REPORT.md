# Публичный отчёт Allure

[Дипломный отчёт](https://dubrovina23.github.io/yougile-diploma-qa/) показывает сохранённый прогон от 4 декабря 2026 года. За 1 минуту 18 секунд прошли все 13 сценариев: семь API и шесть UI. В карточках доступны шаги и фактическое время выполнения. Для публикации сохранены только названия, статусы и время сценариев и шагов.

[Последний отчёт API-тестов на GitHub](https://dubrovina23.github.io/yougile-diploma-qa/api/) обновляется через **Actions → Publish Allure API report → Run workflow → main → Run workflow**. Без ключа выполняется API-006, остальные шесть сценариев пропускаются. Для их запуска добавьте ключ отдельного учебного аккаунта в **Settings → Secrets and variables → Actions → New repository secret** под именем `YOUGILE_API_KEY`. Требования к доске и локальному профилю Chrome описаны в README.

Источник GitHub Pages — GitHub Actions. Перед загрузкой workflow проверяет файлы обоих отчётов.
