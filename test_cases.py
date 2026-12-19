"""Selenium lab final - Problem 7: 12 test cases with a PASS / FAIL summary.
Run:  python test_cases.py
Needs index.html in the same folder.
"""
import pathlib
import time
import unittest

from selenium import webdriver
from selenium.common.exceptions import NoAlertPresentException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# ---------- tune these ----------
STUDENT = "YOUR NAME"
PAUSE = 1.5        # seconds each pop-up / result stays visible (0 = full speed)
KEEP_OPEN = True   # browser stays open until you press Enter
# --------------------------------

PAGE = (pathlib.Path(__file__).parent / "index.html").resolve().as_uri()


class DialogTestCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.driver = webdriver.Chrome()
        cls.driver.maximize_window()
        cls.wait = WebDriverWait(cls.driver, 10)

    @classmethod
    def tearDownClass(cls):
        if not KEEP_OPEN:
            cls.driver.quit()

    def setUp(self):
        self.driver.get(PAGE)

    def tearDown(self):
        # make sure a failed test never leaves a pop-up open for the next one
        try:
            self.driver.switch_to.alert.dismiss()
        except NoAlertPresentException:
            pass

    # ----- helpers -----
    def click(self, element_id):
        self.driver.find_element(By.ID, element_id).click()
        return self.wait.until(EC.alert_is_present())

    def result_text(self, expected):
        """Wait until #result contains the expected text, then return it."""
        self.wait.until(EC.text_to_be_present_in_element((By.ID, "result"), expected))
        time.sleep(PAUSE)
        return self.driver.find_element(By.ID, "result").text

    # ----- page checks -----
    def test_tc01_page_title(self):
        """Page title is 'Dialog Lab'"""
        self.assertEqual(self.driver.title, "Dialog Lab")

    def test_tc02_initial_result(self):
        """Result box says 'Nothing yet' before any click"""
        self.assertEqual(self.driver.find_element(By.ID, "result").text, "Nothing yet")

    def test_tc03_no_alert_on_load(self):
        """No pop-up is open when the page loads"""
        with self.assertRaises(NoAlertPresentException):
            self.driver.switch_to.alert

    # ----- JS alert -----
    def test_tc04_alert_text(self):
        """JS Alert shows the text 'I am a JS Alert'"""
        alert = self.click("btn-alert")
        time.sleep(PAUSE)
        self.assertEqual(alert.text, "I am a JS Alert")
        alert.accept()

    def test_tc05_alert_accept(self):
        """Accepting the alert shows the success message"""
        alert = self.click("btn-alert")
        time.sleep(PAUSE)
        alert.accept()
        self.assertEqual(self.result_text("successfully"), "You successfully clicked an alert")

    # ----- JS confirm -----
    def test_tc06_confirm_text(self):
        """JS Confirm shows the text 'I am a JS Confirm'"""
        alert = self.click("btn-confirm")
        time.sleep(PAUSE)
        self.assertEqual(alert.text, "I am a JS Confirm")
        alert.accept()

    def test_tc07_confirm_accept(self):
        """Accepting the confirm shows 'You clicked: Ok'"""
        alert = self.click("btn-confirm")
        time.sleep(PAUSE)
        alert.accept()
        self.assertEqual(self.result_text("Ok"), "You clicked: Ok")

    def test_tc08_confirm_dismiss(self):
        """Dismissing the confirm shows 'You clicked: Cancel'"""
        alert = self.click("btn-confirm")
        time.sleep(PAUSE)
        alert.dismiss()
        self.assertEqual(self.result_text("Cancel"), "You clicked: Cancel")

    # ----- JS prompt -----
    def test_tc09_prompt_text(self):
        """JS Prompt shows the text 'I am a JS prompt'"""
        alert = self.click("btn-prompt")
        time.sleep(PAUSE)
        self.assertEqual(alert.text, "I am a JS prompt")
        alert.accept()

    def test_tc10_prompt_input_accept(self):
        """Typed prompt text appears in the page after accepting"""
        message = f"Hello from {STUDENT}"
        alert = self.click("btn-prompt")
        alert.send_keys(message)
        time.sleep(PAUSE)
        alert.accept()
        self.assertEqual(self.result_text("Hello"), f"You entered: {message}")

    def test_tc11_prompt_dismiss(self):
        """Dismissing the prompt shows 'You entered: null'"""
        alert = self.click("btn-prompt")
        time.sleep(PAUSE)
        alert.dismiss()
        self.assertEqual(self.result_text("null"), "You entered: null")

    # ----- theme switch -----
    def test_tc12_theme_switch(self):
        """Clicking the brick dot switches the theme to 'brick'"""
        self.driver.find_element(By.ID, "t-brick").click()
        time.sleep(PAUSE)
        theme = self.driver.find_element(By.TAG_NAME, "html").get_attribute("data-theme")
        self.assertEqual(theme, "brick")


class TableResult(unittest.TestResult):
    """Collects results and prints one line per test as it finishes."""
    def __init__(self):
        super().__init__()
        self.rows = []

    def startTest(self, test):
        self._t0 = time.perf_counter()
        super().startTest(test)

    def _add(self, test, status, detail=""):
        tc = test._testMethodName.split("_")[1].upper()
        desc = test.shortDescription()
        secs = time.perf_counter() - self._t0
        self.rows.append((tc, desc, status, secs, detail))
        print(f"  {tc:<5} {status:<5} {desc}")

    def addSuccess(self, test):
        super().addSuccess(test)
        self._add(test, "PASS")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self._add(test, "FAIL", str(err[1]).splitlines()[0])

    def addError(self, test, err):
        super().addError(test, err)
        self._add(test, "ERROR", str(err[1]).splitlines()[0])


def print_test_list(suite):
    print("\nLIST OF TEST CASES")
    print("-" * 70)
    for test in suite:
        tc = test._testMethodName.split("_")[1].upper()
        print(f"  {tc:<5} {test.shortDescription()}")
    print("-" * 70)


def print_summary(result):
    print("\nSUMMARY")
    print("=" * 70)
    print(f"  {'ID':<5} {'Result':<7} {'Time':>7}   Description")
    print("-" * 70)
    for tc, desc, status, secs, _ in result.rows:
        print(f"  {tc:<5} {status:<7} {secs:>6.1f}s   {desc}")
    print("-" * 70)
    passed = sum(1 for r in result.rows if r[2] == "PASS")
    print(f"  Total: {len(result.rows)}   Passed: {passed}   Failed: {len(result.rows) - passed}")
    print("=" * 70)
    for tc, desc, status, _, detail in result.rows:
        if status != "PASS":
            print(f"  {tc} {status}: {detail}")


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(DialogTestCases)
    print_test_list(suite)
    print("\nRUNNING...")
    result = TableResult()
    suite.run(result)
    print_summary(result)
    if KEEP_OPEN:
        input("\nPress Enter to close the browser... ")
        DialogTestCases.driver.quit()