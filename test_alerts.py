"""Selenium lab final - Problem 7: JS Alerts, Confirms and Prompts.
Run:  python test_alerts.py
Output: report.html (themed) next to this file.
"""
import datetime
import html
import pathlib
import time
import unittest

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# ---------- personalise / tune these ----------
STUDENT = "Sanzida"
THEME = "lavender"     # "lavender" or "brick"
PAGE_PAUSE = 3         # seconds the page stays visible before each test starts
STEP_PAUSE = 3         # seconds each pop-up stays on screen before we act on it
RESULT_PAUSE = 4       # seconds the final result text stays visible after the test
KEEP_OPEN = True       # True = browser stays open until you press Enter
# -----------------------------------------------

HERE = pathlib.Path(__file__).parent
PAGE = (HERE / "index.html").resolve().as_uri()
THEMES = {
    "lavender": dict(bg="#f1ecfb", card="#fbf9ff", ink="#2d2347", accent="#7b5fd0", line="#d9cff2"),
    "brick":    dict(bg="#f6e4dc", card="#fff8f5", ink="#3b1712", accent="#b5361f", line="#ebc5b8"),
}


class AlertTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.driver = webdriver.Chrome()      # Selenium Manager finds the driver
        cls.driver.maximize_window()
        cls.wait = WebDriverWait(cls.driver, 10)

    @classmethod
    def tearDownClass(cls):
        if KEEP_OPEN:
            input("\nAll tests finished. Press Enter to close the browser... ")
        cls.driver.quit()

    def setUp(self):
        self.driver.get(PAGE)
        self.driver.execute_script(f"document.documentElement.dataset.theme='{THEME}'")
        self.note = ""
        time.sleep(PAGE_PAUSE)               # let the audience see the page first

    def result_text(self):
        return self.driver.find_element(By.ID, "result").text

    def test_1_basic_alert_accept(self):
        self.driver.find_element(By.ID, "btn-alert").click()
        alert = self.wait.until(EC.alert_is_present())
        text = alert.text
        self.note = f'Alert said: "{text}"'
        self.assertEqual(text, "I am a JS Alert")
        time.sleep(STEP_PAUSE)               # pop-up stays visible
        alert.accept()
        self.assertEqual(self.result_text(), "You successfully clicked an alert")
        time.sleep(RESULT_PAUSE)             # result text stays visible

    def test_2_confirm_dismiss(self):
        self.driver.find_element(By.ID, "btn-confirm").click()
        alert = self.wait.until(EC.alert_is_present())
        self.note = f'Confirm said: "{alert.text}"'
        time.sleep(STEP_PAUSE)
        alert.dismiss()
        self.assertEqual(self.result_text(), "You clicked: Cancel")
        time.sleep(RESULT_PAUSE)

    def test_3_prompt_send_keys_accept(self):
        message = f"Hello from {STUDENT}"
        self.driver.find_element(By.ID, "btn-prompt").click()
        alert = self.wait.until(EC.alert_is_present())
        time.sleep(STEP_PAUSE / 2)           # show the empty prompt first
        alert.send_keys(message)
        self.note = f'Typed: "{message}"'
        time.sleep(STEP_PAUSE)               # show the typed text
        alert.accept()
        self.assertEqual(self.result_text(), f"You entered: {message}")
        time.sleep(RESULT_PAUSE)


class ReportResult(unittest.TextTestResult):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.rows = []

    def startTest(self, test):
        self._t0 = time.perf_counter()
        super().startTest(test)

    def _log(self, test, status, detail=""):
        self.rows.append((test._testMethodName, status,
                          time.perf_counter() - self._t0,
                          getattr(test, "note", ""), detail))

    def addSuccess(self, test):
        super().addSuccess(test); self._log(test, "PASS")

    def addFailure(self, test, err):
        super().addFailure(test, err); self._log(test, "FAIL", str(err[1]))

    def addError(self, test, err):
        super().addError(test, err); self._log(test, "ERROR", str(err[1]))


def write_report(rows):
    c = THEMES[THEME]
    passed = sum(1 for r in rows if r[1] == "PASS")
    body = ""
    for name, status, secs, note, detail in rows:
        colour = c["accent"] if status == "PASS" else "#c0392b"
        body += (f"<tr><td>{html.escape(name)}</td>"
                 f"<td style='color:{colour};font-weight:700'>{status}</td>"
                 f"<td>{secs:.2f}s</td>"
                 f"<td>{html.escape(note or detail)}</td></tr>")
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Report</title>
<style>
body{{margin:0;padding:40px 20px;background:{c['bg']};color:{c['ink']};font-family:Georgia,serif}}
main{{max-width:820px;margin:auto}}
h1{{margin:0;font-size:2.4rem}}
.meta{{opacity:.7;margin:6px 0 24px}}
.score{{display:inline-block;background:{c['accent']};color:#fff;padding:8px 20px;border-radius:999px;margin-bottom:20px;font-family:sans-serif}}
table{{width:100%;border-collapse:collapse;background:{c['card']};border-radius:16px;overflow:hidden;font-family:sans-serif}}
th{{background:{c['accent']};color:#fff;text-align:left;padding:12px}}
td{{padding:12px;border-top:1px solid {c['line']}}}
</style></head><body><main>
<h1>JS Dialog Test Report</h1>
<p class="meta">{html.escape(STUDENT)} &middot; {datetime.datetime.now():%d %b %Y, %H:%M}</p>
<div class="score">{passed} of {len(rows)} passed</div>
<table><tr><th>Test</th><th>Status</th><th>Time</th><th>Details</th></tr>{body}</table>
</main></body></html>"""
    (HERE / "report.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(AlertTests)
    result = unittest.TextTestRunner(resultclass=ReportResult, verbosity=2).run(suite)
    write_report(result.rows)
    print("Report written to", HERE / "report.html")
