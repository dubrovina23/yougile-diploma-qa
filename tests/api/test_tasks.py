
import os
from collections.abc import Callable, Iterator
from uuid import uuid4

import allure
import pytest
import requests


pytestmark = [
    pytest.mark.api,
    allure.story("Управление задачами YouGile"),
]
BASE_URL = os.environ.get(
    "YOUGILE_BASE_URL",
    "https://ru.yougile.com/api-v2",
).rstrip("/")


def call(
    session: requests.Session,
    method: str,
    path: str,
    **kwargs: object,
) -> requests.Response:
    return session.request(
        method,
        f"{BASE_URL}/{path}",
        timeout=20,
        **kwargs,
    )


@pytest.fixture
def client() -> Iterator[requests.Session]:
    token = os.getenv("YOUGILE_API_KEY")
    if not token:
        pytest.skip("Для проверки требуется YOUGILE_API_KEY")
    with requests.Session() as session:
        session.headers["Authorization"] = f"Bearer {token}"
        yield session


def find_id(
    client: requests.Session,
    resource: str,
    title: str,
    **filters: str,
) -> str:
    offset = 0
    matches = []

    while True:
        response = call(
            client,
            "GET",
            resource,
            params={
                **filters,
                "limit": 100,
                "offset": offset,
            },
        )
        assert response.status_code == 200, response.status_code
        page = response.json()
        rows = page["content"]

        matches.extend(
            row["id"]
            for row in rows
            if row.get("title") == title
            and not row.get("deleted")
            and all(
                row.get(key) == value
                for key, value in filters.items()
            )
        )

        if not page["paging"]["next"]:
            break

        assert rows, "API вернул пустую страницу с признаком продолжения"
        offset += len(rows)

    assert len(matches) == 1, (
        f"Ожидался один объект {title}, найдено {len(matches)}"
    )
    return matches[0]


@pytest.fixture
def board(client: requests.Session) -> str:
    project = find_id(client, "projects", "QA Diploma Project")
    return find_id(
        client,
        "boards",
        "Task Management",
        projectId=project,
    )


@pytest.fixture
def source(client: requests.Session, board: str) -> str:
    return find_id(
        client,
        "columns",
        "To Do",
        boardId=board,
    )


@pytest.fixture
def create_task(
    client: requests.Session,
    source: str,
) -> Iterator[Callable[[str], str]]:
    created = []

    def create(title: str) -> str:
        result = call(
            client,
            "POST",
            "tasks",
            json={
                "title": title,
                "columnId": source,
            },
        )
        assert result.status_code == 201, result.status_code
        task_id = result.json()["id"]
        assert isinstance(task_id, str) and task_id
        created.append(task_id)
        return task_id

    yield create

    for task_id in created:
        result = call(
            client,
            "PUT",
            f"tasks/{task_id}",
            json={"deleted": True},
        )
        assert result.status_code == 200, (
            f"Не удалось удалить тестовую задачу {task_id}"
        )


def read_task(
    client: requests.Session,
    task_id: str,
) -> dict:
    result = call(client, "GET", f"tasks/{task_id}")
    assert result.status_code == 200, result.status_code
    task = result.json()
    assert task["id"] == task_id
    return task


@allure.title("API-001 — Получение списка проектов")
def test_api_001_projects(client: requests.Session) -> None:
    with allure.step("Получить проекты и найти учебный проект"):
        assert find_id(client, "projects", "QA Diploma Project")


@allure.title("API-002 — Создание задачи")
def test_api_002_create(
    client: requests.Session,
    source: str,
    create_task: Callable[[str], str],
) -> None:
    title = f"QA API-002 {uuid4()}"
    with allure.step(
        "Создать задачу и проверить сохранённые название и колонку"
    ):
        task = read_task(client, create_task(title))
        assert (task["title"], task["columnId"]) == (title, source)


@allure.title("API-003 — Чтение задачи по ID")
def test_api_003_read(
    client: requests.Session,
    source: str,
    create_task: Callable[[str], str],
) -> None:
    title = f"QA API-003 {uuid4()}"
    task_id = create_task(title)
    with allure.step(
        "Получить подготовленную задачу по её ID и сверить поля"
    ):
        task = read_task(client, task_id)
        assert (task["title"], task["columnId"]) == (title, source)


@allure.title("API-004 — Изменение названия и описания")
def test_api_004_edit(
    client: requests.Session,
    source: str,
    create_task: Callable[[str], str],
) -> None:
    task_id = create_task(f"QA API-004 {uuid4()}")
    changes = {
        "title": f"Обновлено {uuid4()}",
        "description": "Новое описание",
    }
    with allure.step(
        "Сохранить изменения и повторно прочитать задачу"
    ):
        result = call(
            client,
            "PUT",
            f"tasks/{task_id}",
            json=changes,
        )
        assert result.status_code == 200
        task = read_task(client, task_id)
        assert task["title"] == changes["title"]
        assert task["description"] == changes["description"]
        assert task["columnId"] == source


@allure.title("API-005 — Перемещение задачи")
def test_api_005_move(
    client: requests.Session,
    board: str,
    create_task: Callable[[str], str],
) -> None:
    target = find_id(
        client,
        "columns",
        "In Progress",
        boardId=board,
    )
    title = f"QA API-005 {uuid4()}"
    task_id = create_task(title)
    with allure.step(
        "Переместить задачу и проверить колонку через GET"
    ):
        result = call(
            client,
            "PUT",
            f"tasks/{task_id}",
            json={"columnId": target},
        )
        assert result.status_code == 200
        task = read_task(client, task_id)
        assert (task["title"], task["columnId"]) == (title, target)


@allure.title("API-006 — Запрос списка проектов без токена")
def test_api_006_no_token() -> None:
    with allure.step(
        "Отправить запрос без авторизации и проверить отказ"
    ):
        with requests.Session() as session:
            result = call(session, "GET", "projects")
            assert result.status_code == 401, result.status_code
            assert "content" not in result.json()


@allure.title("API-007 — Запрос отсутствующей задачи")
def test_api_007_unknown_task(client: requests.Session) -> None:
    with allure.step("Запросить случайный UUID и проверить ответ"):
        result = call(client, "GET", f"tasks/{uuid4()}")
        assert result.status_code == 404, result.status_code
        assert "id" not in result.json()
