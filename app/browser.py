import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from .config import Config
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime, timedelta


class SeleniumMixin:
    DELAY = 10
    HEADLESS_OPTION = True
    USE_PRODUCTION_GRID = False
    GRID_USERNAME = 'YKaeBlhZCeKxuLiEtMCImEkERQYrNJcC'
    GRID_PASSWORD = 'kdGLpOASTbfdNnI60bFcFQHnwwE95HCf'
    SELENIUM_GRID_ADDRESS = 'localhost:4444'

    USERAGENT = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/98.0.4758.102 Safari/537.36"
    )

    def __init__(self):
        self._driver = None

    @property
    def browser(self):
        if self._driver is None:
            options = webdriver.ChromeOptions()
            options.add_argument("user-agent=" + self.USERAGENT)
            options.add_argument("--start-maximized")
            if self.HEADLESS_OPTION:
                options.add_argument("--headless")
            if self.SELENIUM_GRID_ADDRESS:
                # self._driver = webdriver.Remote(
                #     command_executor=self.SELENIUM_GRID_ADDRESS,
                #     options=options
                # )
                if self.USE_PRODUCTION_GRID:
                    grid_url = (
                        f"http://{self.GRID_USERNAME}:{self.GRID_PASSWORD}"
                        f"@{self.SELENIUM_GRID_ADDRESS}/wd/hub"
                    )
                else:
                    grid_url = f'http://{self.SELENIUM_GRID_ADDRESS}'

                self._driver = webdriver.Remote(
                    command_executor=grid_url,
                    options=options
                )
            else:
                self._driver = webdriver.Chrome(options=options)
        return self._driver

    def get_page_source(self, url: str) -> str:
        """
        Loads the given URL in the browser and returns the page source (HTML).
        """
        driver = self.browser
        driver.get(url)
        return driver.page_source


    def wait_for_element(self, xpath, timeout=None):
        timeout = timeout or self.DELAY
        elem = WebDriverWait(self.browser, timeout).until(
            EC.presence_of_element_located((By.XPATH, xpath)))
        return elem

    def get_element(self, xpath, wait=False, timeout=None, multi=False):
        """
        This func is used to verify if element exists or not without generating error.
        """
        try:
            if wait:
                self.wait_for_element(xpath, timeout or self.DELAY)
            return self.browser.find_elements('xpath', xpath) if multi else self.browser.find_element('xpath', xpath)
        except Exception:
            return

    def click_element(self, xpath, via_js=False, **kwargs):
        """
        :param str xpath: Locator of an element
        :param any kwargs: parameters for the get_element method.
        """
        element = self.get_element(xpath, **kwargs)
        if element:
            if via_js:
                self.browser.execute_script("return arguments[0].click();", element)
            else:
                element.click()
            return True
        else:
            self.log.exception("Failed to click on the element.")

    def handle_prompt(self, xpath, timeout=None):
        """
        Handle prompt: Use to handle the initial prompt like, cookie or ads prompts etc.
        """
        try:
            self.wait_for_element(xpath, timeout or self.DELAY)
            elem = self.browser.find_element('xpath', xpath)
            if elem is not None:
                elem.click()
        except Exception as e:
            self.log.exception("Handling prompt failed.")

    def wait_until_element_exists(self, xpath, timeout=60, sleep_time=5):
        """
        This function is used to wait until the element exists in a specific time conditional loop
        """
        stop_time = datetime.now() + timedelta(seconds=timeout)
        while stop_time > datetime.now():
            try:
                if not self.browser.find_element('xpath', xpath):
                    break
            except Exception:
                break
            time.sleep(sleep_time)

    def wait_until_element_is_displayed(self, xpath, timeout=10, sleep_time=0.5):
        """
        This function is used to wait until the element is displayed in the web page.
        """
        time.sleep(sleep_time)
        stop_time = datetime.now() + timedelta(seconds=timeout)
        while stop_time > datetime.now():
            try:
                if not self.get_element(xpath).is_displayed():
                    break
            except Exception:
                break

    def click_button_when_enabled(self, xpath, timeout=10, sleep_time=1):
        """
        This method is used to click on the button when it became enabled.
        This can be added dynamically for future -> elem.get_attribute("aria-disabled") == "false"
        """
        time.sleep(sleep_time)
        stop_time = datetime.now() + timedelta(seconds=timeout)
        while stop_time > datetime.now():
            try:
                button = self.get_element(xpath)
                if button.is_enabled():
                    button.click()
                    break
            except Exception:
                break
