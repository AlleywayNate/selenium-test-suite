"""
API-layer test suite for httpbin.org/post (order form endpoint).
Tests form submission behavior via HTTP POST — no browser required.

Run with: pytest tests/ -v
"""
import pytest
import requests

BASE_URL = "https://httpbin.org/post"
TIMEOUT = 10


class TestOrderFormHappyPath:
    """TC-01: Valid form data is accepted and echoed correctly."""

    def test_valid_submission_returns_200(self):
        """A fully populated form POST should return HTTP 200."""
        resp = requests.post(BASE_URL, data={
            "custname": "Jane Smith",
            "custtel": "555-0100",
            "custemail": "jane@example.com",
            "size": "medium",
            "topping": "cheese",
            "comments": "Extra napkins please.",
            "delivery": "18:30",
        }, timeout=TIMEOUT)
        assert resp.status_code == 200

    def test_valid_submission_echoes_all_fields(self):
        """Response JSON should echo every submitted field."""
        payload = {
            "custname": "Jane Smith",
            "custtel": "555-0100",
            "custemail": "jane@example.com",
            "size": "large",
            "topping": "onion",
        }
        resp = requests.post(BASE_URL, data=payload, timeout=TIMEOUT)
        form_data = resp.json().get("form", {})

        for field, value in payload.items():
            assert form_data.get(field) == value, \
                f"Field '{field}' not echoed correctly. Got: {form_data.get(field)}"

    def test_content_type_is_json(self):
        """Response content-type should be application/json."""
        resp = requests.post(BASE_URL, data={"custname": "Test"}, timeout=TIMEOUT)
        assert "application/json" in resp.headers.get("Content-Type", "")


class TestOrderFormInvalidInput:
    """TC-02: Invalid and empty inputs are handled gracefully."""

    def test_empty_body_returns_200_with_empty_form(self):
        """
        httpbin.org accepts empty POSTs (no server-side required validation).
        This test documents that behavior — real apps should return 400 here.
        Verifies baseline: empty submission does not crash the endpoint.
        """
        resp = requests.post(BASE_URL, data={}, timeout=TIMEOUT)
        assert resp.status_code == 200
        assert resp.json().get("form") == {}

    def test_missing_required_name_field(self):
        """
        Submitting without custname — endpoint accepts it (no server validation).
        This test documents the gap: client-side HTML5 validation is the only gate.
        A hardened API would return 422 here.
        """
        resp = requests.post(BASE_URL, data={
            "custtel": "555-0199",
            "size": "small",
        }, timeout=TIMEOUT)
        assert resp.status_code == 200
        form_data = resp.json().get("form", {})
        assert "custname" not in form_data, \
            "custname should be absent when not submitted"

    def test_oversized_comments_field(self):
        """Edge: very long comment string (1000 chars) should not cause server error."""
        resp = requests.post(BASE_URL, data={
            "custname": "Test User",
            "comments": "x" * 1000,
        }, timeout=TIMEOUT)
        assert resp.status_code == 200
        assert len(resp.json()["form"]["comments"]) == 1000


class TestOrderFormEdgeCases:
    """TC-03: Edge cases including special characters and multiple values."""

    def test_special_characters_in_name(self):
        """Names with apostrophes, hyphens, and accented chars should round-trip cleanly."""
        name = "O'Brien-López"
        resp = requests.post(BASE_URL, data={"custname": name}, timeout=TIMEOUT)
        assert resp.status_code == 200
        echoed = resp.json()["form"].get("custname", "")
        assert echoed == name, f"Special char name not preserved. Got: '{echoed}'"

    def test_multiple_toppings_submitted(self):
        """Selecting multiple toppings should produce a list in the response."""
        resp = requests.post(BASE_URL, data=[
            ("custname", "Test"),
            ("topping", "cheese"),
            ("topping", "onion"),
            ("topping", "mushroom"),
        ], timeout=TIMEOUT)
        assert resp.status_code == 200
        toppings = resp.json()["form"].get("topping")
        assert isinstance(toppings, list), "Multiple toppings should be a list"
        assert len(toppings) == 3

    def test_numeric_string_in_name_field(self):
        """Name field with all digits should be accepted as a string."""
        resp = requests.post(BASE_URL, data={"custname": "12345"}, timeout=TIMEOUT)
        assert resp.status_code == 200
        assert resp.json()["form"]["custname"] == "12345"

    def test_unicode_emoji_in_comments(self):
        """Comments with emoji characters should not break the endpoint."""
        resp = requests.post(BASE_URL, data={
            "custname": "Emoji Test",
            "comments": "Looks great! 🍕🎉",
        }, timeout=TIMEOUT)
        assert resp.status_code == 200
