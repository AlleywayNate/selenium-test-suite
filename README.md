# Selenium Test Suite

Web application test suite covering API-layer and UI-layer (Selenium) testing of a form submission workflow. Built as a portfolio demonstration of QA automation skills.

**Target:** httpbin.org/forms/post — a public, stable HTML form endpoint that echoes submitted data as JSON.

## Test Coverage

| ID | Layer | Type | Description |
|---|---|---|---|
| TC-01a | API | Happy Path | Valid full form submission returns 200 and echoes all fields |
| TC-01b | API | Happy Path | Response Content-Type is application/json |
| TC-01c | API | Happy Path | Each submitted field value is preserved exactly |
| TC-02a | API | Invalid Input | Empty body returns 200 with empty form (documents baseline) |
| TC-02b | API | Invalid Input | Missing custname field is absent from response |
| TC-02c | API | Invalid Input | Oversized comments field (1000 chars) does not cause server error |
| TC-03a | API | Edge Case | Special chars in name (apostrophe, hyphen, accent) round-trip cleanly |
| TC-03b | API | Edge Case | Multiple topping values produce a list in the response |
| TC-03c | API | Edge Case | Numeric string in name field accepted as string |
| TC-03d | API | Edge Case | Emoji in comments field does not break endpoint |
| TC-UI-01 | Browser | Happy Path | Form fills, submits, navigates to response page with correct values |
| TC-UI-02 | Browser | Invalid Input | Missing required field blocks submit (HTML5 validation) |
| TC-UI-03 | Browser | Edge Case | Special character name appears in response page |

## Setup

```bash
pip install -r requirements.txt
```

For UI tests, install Chrome and ChromeDriver:
```bash
# Ubuntu/Debian
sudo apt-get install -y chromium-browser chromium-driver
```

## Running Tests

```bash
# All tests (UI tests auto-skip if Chrome unavailable)
pytest tests/ -v

# API tests only
pytest tests/test_order_form_api.py -v

# UI tests only (requires Chrome)
pytest tests/test_order_form_ui.py -v
```

## Test Design Decisions

**Why httpbin.org?**
Public, stable, and returns a JSON echo of every POST — ideal for verifying form submission behavior without needing to spin up a local app.

**Why both API and UI tests?**
Production QA suites test at both layers. API tests run fast and catch server-side behavior. UI tests verify the user experience and browser-enforced validation (like HTML5 `required`). TC-02b documents a key finding: the API has no server-side required field validation — only the browser blocks empty `custname` submissions. This gap would be a defect in a real application.

**Why document "expected failures"?**
TC-02a and TC-02b intentionally test for behavior that a hardened app *should* reject (empty form, missing required field). Documenting that the endpoint accepts these — and noting that a real app should return 422 — demonstrates understanding of where validation responsibilities live.

## Skills Demonstrated

- Pytest: fixtures, class-based test organization, parametrization-ready structure
- Selenium WebDriver: headless Chrome, explicit waits, CSS selectors, form interaction
- HTTP testing: `requests` library, status codes, JSON response parsing
- Test design: happy path / invalid input / edge case coverage
- Graceful degradation: UI tests skip cleanly when browser unavailable
