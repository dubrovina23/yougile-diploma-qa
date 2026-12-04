
import allure
import pytest

from pages.board import Board


pytestmark = [
    pytest.mark.ui,
    allure.story("Управление задачами на доске YouGile"),
]


@allure.title("UI-001 — Создание задачи с названием")
def test_ui_001_create(board: Board, task_name: str) -> None:
    with allure.step(
        "Создать задачу в To Do и сверить карточку после обновления"
    ):
        task_id = board.create("To Do", task_name)
        board.reopen_card_on_board(task_id, "To Do", task_name)


@allure.title("UI-002 — Создание задачи с названием и описанием")
def test_ui_002_create_with_description(
    board: Board,
    task_name: str,
) -> None:
    description = f"Проверка описания {task_name}"
    with allure.step("Создать задачу и сохранить описание"):
        task_id = board.create("To Do", task_name)
        board.open_card(task_id)
        board.set_description(description)

    with allure.step("Повторно открыть карточку и сверить оба поля"):
        board.reopen_card_on_board(task_id, "To Do", task_name)
        board.open_card(task_id)
        assert board.panel_title().text == task_name
        board.click_text("Описание")
        board.check_description(description)


@allure.title("UI-003 — Редактирование названия")
def test_ui_003_rename(board: Board, task_name: str) -> None:
    updated = f"{task_name} обновлена"
    with allure.step("Открыть отдельную задачу и изменить название"):
        task_id = board.create("To Do", task_name)
        board.open_card(task_id)
        board.rename(updated)

    with allure.step("Открыть сохранённую карточку и сверить название"):
        board.reopen_card_on_board(task_id, "To Do", updated)
        board.open_card(task_id)
        assert board.panel_title().text == updated


@allure.title("UI-004 — Редактирование описания")
def test_ui_004_edit_description(
    board: Board,
    task_name: str,
) -> None:
    updated = f"Описание после редактирования {task_name}"
    with allure.step("Подготовить карточку с исходным описанием"):
        task_id = board.create("To Do", task_name)
        board.open_card(task_id)
        board.set_description("Исходное описание")

    with allure.step(
        "Заменить описание и сверить его после повторного открытия"
    ):
        board.set_description(updated)
        board.reopen_card_on_board(task_id, "To Do", task_name)
        board.open_card(task_id)
        board.click_text("Описание")
        board.check_description(updated)


@pytest.mark.parametrize(
    ("source", "target"),
    [
        pytest.param("To Do", "In Progress", id="UI-005"),
        pytest.param("In Progress", "Done", id="UI-006"),
    ],
)
@allure.title("{param_id} — Перемещение из {source} в {target}")
def test_ui_move(
    board: Board,
    source: str,
    target: str,
    request: pytest.FixtureRequest,
) -> None:
    from uuid import uuid4

    name = f"QA {request.node.callspec.id} {uuid4().hex[:12]}"

    with allure.step(
        "Создать карточку в исходной колонке и перетащить в целевую"
    ):
        task_id = board.create(source, name)
        board.move(task_id, target)
        board.check_card(target, task_id, name)

    with allure.step(
        "Обновить доску и проверить единственный экземпляр карточки"
    ):
        board.reopen_card_on_board(task_id, target, name)
