"""
UI-layer (Selenium) test suite for httpbin.org/forms/post.
Requires Chrome + ChromeDriver. Run after installing requirements:

    pip install -r requirements.txt
    pytest tests/test_order_form_ui.py -v

These tests are skipped automatically when Chrome is unavailable,
so the full test run (pytest tests/) always completes in CI.
"""
import pytest

# Gracefully skip if selenium or chromedriver is not available
selenium = pytest.importorskip("selenium", reason="selenium not installed")

from selenium import webdriver  # noqa: E402
from selenium.webdriver.common.by import By  # noqa: E402
from selenium.webdriver.chrome.options import Options  # noqa: E402
from selenium.webdriver.support.ui import WebDriverWait  # noqa: E402
from selenium.webdriver.support import expected_conditions as EC  # noqa: E402

FORM_URL = "https://httpbin.org/forms/post"


def chrome_available():
    """Returns True if Chrome + ChromeDriver can be launched."""
    try:
        opts = Options()
        opts.add_argument("--headless")
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-dev-shm-usage")
        d = webdriver.Chrome(options=opts)
        d.quit()
        return True
    except Exception:
        return False


skip_no_chrome = pytest.mark.skipif(
    not chrome_available(),
    reason="Chrome/ChromeDriver not available in this environment"
)


@pytest.fixture(scope="module")
def driver():
    opts = Options()
    opts.add_argument("--headless")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    d = webdriver.Chrome(options=opts)
    d.implicitly_wait(5)
    yield d
    d.quit()


@skip_no_chrome
class TestOrderFormUI:
    """Browser-level tests — verify form renders, submits, and validates correctly."""

    def test_happy_path_form_submission(self, driver):
        """
        TC-UI-01: Valid form submission navigates to response page
        and echoes submitted values.
        """
        driver.get(FORM_URL)
        wait = WebDriverWait(driver, 10)

        driver.find_element(By.CSS_SELECTOR, "input[name='custname']").send_keys("Jane Smith")
        driver.find_element(By.CSS_SELECTOR, "input[name='custtel']").send_keys("555-0100")
        driver.find_element(By.CSS_SELECTOR, "input[name='custemail']").send_keys("jane@example.com")
        driver.find_element(By.CSS_SELECTOR, "input[value='medium']").click()
        driver.find_element(By.CSS_SELECTOR, "input[value='cheese']").click()
        driver.find_element(By.CSS_SELECTOR, "textarea[name='comments']").send_keys("Extra napkins please.")
        driver.find_element(By.CSS_SELECTOR, "input[name='delivery']").send_keys("18:30")
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

        wait.until(EC.url_contains("httpbin.org/post"))
        body = driver.find_element(By.TAG_NAME, "body").text

        assert "Jane Smith" in body
        assert "jane@example.com" in body
        assert "medium" in body

    def test_empty_required_field_blocks_submit(self, driver):
        """
        TC-UI-02: Submitting without custname should not navigate away.
        HTML5 required validation should block the form.
        """
        driver.get(FORM_URL)
        driver.find_element(By.CSS_SELECTOR, "input[value='small']").click()
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

        assert "httpbin.org/post" not in driver.current_url
        assert "forms/post" in driver.current_url

    def test_special_characters_round_trip(self, driver):
        """TC-UI-03: Name with special chars should appear in the response."""
        driver.get(FORM_URL)
        wait = WebDriverWait(driver, 10)

        driver.find_element(By.CSS_SELECTOR, "input[name='custname']").send_keys("O'Brien-López")
        driver.find_element(By.CSS_SELECTOR, "input[value='large']").click()
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

        wait.until(EC.url_contains("httpbin.org/post"))
        body = driver.find_element(By.TAG_NAME, "body").text
        assert "O" in body and "Brien" in body
