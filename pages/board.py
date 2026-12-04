
import base64
import json
from time import monotonic

from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver import ActionChains, Chrome
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait


class Board:
    def __init__(self, driver: Chrome, url: str) -> None:
        self.driver = driver
        self.url = url
        self.wait = WebDriverWait(
            driver,
            12,
            ignored_exceptions=(StaleElementReferenceException,)
        )
        self.created_ids: list[str] = []

    def open(self) -> None:
        self.driver.get(self.url)
        self.column("To Do")

    def reopen_card_on_board(
        self, task_id: str, column: str, name: str
    ) -> None:
        """Verify the saved card after reopening the board."""
        deadline = monotonic() + 60
        while True:
            self.open()
            try:
                self.check_card(column, task_id, name)
                return
            except TimeoutException:
                if monotonic() >= deadline:
                    raise

    def column(self, name: str) -> WebElement:
        path = (
            f"//*[@data-testid='board-column']"
            f"[.//span[normalize-space(text())='{name}']]"
        )
        return self.wait.until(
            ec.visibility_of_element_located((By.XPATH, path))
        )

    def click_text(self, text: str) -> None:
        path = f"//*[not(*) and normalize-space(.)='{text}']"
        self.wait.until(
            ec.element_to_be_clickable((By.XPATH, path))
        ).click()

    def create(self, column: str, name: str) -> str:
        column_path = (
            f"//*[@data-testid='board-column']"
            f"[.//span[normalize-space(text())='{column}']]"
        )

        group = self.column(column)
        group.find_element(
            By.XPATH,
            ".//*[@role='button'][normalize-space(.)='Добавить задачу']"
        ).click()

        field = self.wait.until(
            lambda d: d.find_element(
                By.XPATH, column_path
            ).find_element(By.TAG_NAME, "textarea")
        )
        field.send_keys(name, Keys.ENTER)

        path = (
            f".//*[@data-testid='board-task-card']"
            f"[.//*[@data-testid='board-task-title' "
            f"and normalize-space(.)='{name}']]"
        )

        card = self.wait.until(
            lambda d: d.find_element(
                By.XPATH, column_path
            ).find_element(By.XPATH, path)
        )

        task_id = card.get_attribute("data-task-id")
        assert task_id

        self.created_ids.append(task_id)
        self.wait_for_saved_task(task_id, name)
        return task_id

    def wait_for_saved_task(self, task_id: str, name: str) -> None:
        # YouGile renders the new card before the server echoes the change.
        def received_update(driver):
            for entry in driver.get_log("performance"):
                event = json.loads(entry["message"])["message"]
                if event["method"] != "Network.webSocketFrameReceived":
                    continue
                frame = event["params"]["response"]
                payload = frame["payloadData"]
                if frame["opcode"] == 2:
                    payload = base64.b64decode(payload).decode(
                        "utf-8", "replace"
                    )
                if task_id in payload and name in payload:
                    return True
            return False

        self.wait.until(
            received_update,
            f"Server confirmation for {task_id} ({name})"
        )

    def scroll_columns(self, driver) -> None:
        # Only a window of cards is rendered in long columns.
        driver.execute_script(
            """
            for (const el of document.querySelectorAll(
                '.column-scroll-wrapper'
            )) {
                if (el.clientHeight && el.scrollHeight > el.clientHeight) {
                    const bottom = el.scrollHeight - el.clientHeight;
                    el.scrollTop = el.scrollTop >= bottom - 1
                        ? 0
                        : Math.min(
                            bottom,
                            el.scrollTop + el.clientHeight * 0.8
                        );
                }
            }
            """
        )

    def card(self, task_id: str) -> WebElement:
        selector = (
            f"[data-testid='board-task-card']"
            f"[data-task-id='{task_id}']"
        )

        def visible_card(driver):
            for card in driver.find_elements(By.CSS_SELECTOR, selector):
                if card.is_displayed():
                    return card
            self.scroll_columns(driver)
            return False

        return self.wait.until(
            visible_card, f"Card {task_id} on the board"
        )

    def check_card(
        self,
        column: str,
        task_id: str,
        name: str
    ) -> None:
        selector = (
            f"[data-testid='board-task-card']"
            f"[data-task-id='{task_id}']"
        )

        column_path = (
            f"//*[@data-testid='board-column']"
            f"[.//span[normalize-space(text())='{column}']]"
        )

        def card_is_correct(driver):
            all_cards = driver.find_elements(
                By.CSS_SELECTOR, selector
            )

            if not all_cards:
                self.scroll_columns(driver)
            if len(all_cards) != 1:
                return False

            if not all_cards[0].is_displayed():
                return False

            columns = driver.find_elements(
                By.XPATH, column_path
            )

            if len(columns) != 1:
                return False

            cards = columns[0].find_elements(
                By.CSS_SELECTOR, selector
            )

            if len(cards) != 1 or not cards[0].is_displayed():
                return False

            title = cards[0].find_element(
                By.CSS_SELECTOR,
                "[data-testid='board-task-title']"
            )

            return title.text.strip() == name

        self.wait.until(
            card_is_correct,
            f"Expected {name} ({task_id}) in {column}"
        )

    def open_card(self, task_id: str) -> None:
        self.card(task_id).find_element(
            By.CSS_SELECTOR,
            "[data-testid='board-task-title']"
        ).click()

        self.wait.until(
            ec.visibility_of_element_located(
                (By.CSS_SELECTOR, "span.cursor-text.text-18")
            )
        )

    def panel_title(self) -> WebElement:
        return self.wait.until(
            ec.visibility_of_element_located(
                (By.CSS_SELECTOR, "span.cursor-text.text-18")
            )
        )

    def rename(self, name: str) -> None:
        ActionChains(self.driver).double_click(
            self.panel_title()
        ).perform()

        field = self.wait.until(
            lambda d: (
                d.switch_to.active_element
                if d.switch_to.active_element.tag_name
                in ("textarea", "input")
                else False
            )
        )

        field.send_keys(Keys.CONTROL, "a")
        field.send_keys(name, Keys.ENTER)

        self.wait.until(
            lambda _: self.panel_title().text == name
        )

    def set_description(self, value: str) -> None:
        self.click_text("Описание")
        self.click_text("Редактировать описание")

        editor = self.wait.until(
            ec.element_to_be_clickable(
                (
                    By.CSS_SELECTOR,
                    ".ck-editor__editable[contenteditable=true]"
                )
            )
        )

        editor.click()
        editor.send_keys(Keys.CONTROL, "a")
        editor.send_keys(value)

        self.click_text("Сохранить")
        self.check_description(value)

    def check_description(self, value: str) -> None:
        selector = ".ck-editor__editable[contenteditable=false]"

        self.wait.until(
            lambda d: any(
                element.is_displayed() and element.text == value
                for element in d.find_elements(
                    By.CSS_SELECTOR, selector
                )
            )
        )

    def move(self, task_id: str, to_column: str) -> None:
        card = self.card(task_id)
        target = self.column(to_column).find_element(
            By.CSS_SELECTOR, ".proj-task-container"
        )

        ActionChains(self.driver).drag_and_drop(
            card, target
        ).perform()

    def cleanup(self) -> None:
        if not self.created_ids:
            return

        self.open()

        for task_id in self.created_ids:
            card = self.card(task_id)

            ActionChains(self.driver).move_to_element(
                card
            ).perform()

            card.find_element(
                By.CSS_SELECTOR,
                "[data-testid='board-task-menu']"
            ).click()

            self.click_text("Удалить")

            confirm = (
                By.XPATH,
                "//*[not(*) and normalize-space(.)='Удалить задачу?']"
            )

            self.wait.until(
                lambda d: (
                    ec.staleness_of(card)(d)
                    or d.find_elements(*confirm)
                )
            )

            if self.driver.find_elements(*confirm):
                self.click_text("Удалить")

            self.wait.until(ec.staleness_of(card))
