
import os
from collections.abc import Iterator
from pathlib import Path
from uuid import uuid4

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.webdriver import WebDriver

from pages.board import Board


@pytest.fixture(scope="session")
def chrome() -> Iterator[WebDriver]:
    profile = os.environ.get("YOUGILE_UI_PROFILE")
    if not profile and os.environ.get("LOCALAPPDATA"):
        profile = str(
            Path(os.environ["LOCALAPPDATA"])
            / "YouGileDiploma"
            / "ChromeProfile"
        )

    if not profile or not Path(profile).is_dir():
        pytest.skip(
            "Для UI-прогона нужен отдельный профиль Chrome "
            "с открытой сессией YouGile"
        )

    options = webdriver.ChromeOptions()
    options.add_argument(f"--user-data-dir={Path(profile).resolve()}")
    options.add_argument("--window-size=1600,1000")
    options.set_capability("goog:loggingPrefs", {"performance": "ALL"})

    driver = webdriver.Chrome(options=options)

    try:
        yield driver
    finally:
        driver.quit()


@pytest.fixture
def board(chrome: WebDriver) -> Iterator[Board]:
    url = os.environ.get(
        "YOUGILE_BOARD_URL",
        "https://ru.yougile.com/team/ec26751e144e/"
        "QA-Diploma-Project/Task-Management"
    )

    page = Board(chrome, url)
    page.open()

    try:
        yield page
    finally:
        page.cleanup()


@pytest.fixture
def task_name(request: pytest.FixtureRequest) -> str:
    case = request.node.name.split("_")[2]
    return f"QA UI {case} {uuid4().hex[:12]}"
