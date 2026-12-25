"""Tests for the ad_insights stream request params."""

import pendulum
import pytest

from tap_facebook.streams.ad_insights import AdsInsightStream


def _capture_params(
    monkeypatch: pytest.MonkeyPatch,
    *,
    breakdowns: list[str],
    columns: list[str],
) -> dict:
    stream = object.__new__(AdsInsightStream)
    monkeypatch.setattr(
        stream,
        "_report_definition",
        {
            "name": "default",
            "level": "ad",
            "action_breakdowns": [],
            "action_report_time": "mixed",
            "breakdowns": breakdowns,
            "time_increment_days": 1,
            "action_attribution_windows_view": "1d_view",
            "action_attribution_windows_click": "7d_click",
        },
        raising=False,
    )
    monkeypatch.setattr(stream, "_config", {"end_date": "2026-01-01"}, raising=False)
    monkeypatch.setattr(stream, "_initialize_client", lambda: None)
    monkeypatch.setattr(stream, "_get_selected_columns", lambda: list(columns))
    monkeypatch.setattr(stream, "_get_start_date", lambda _context: pendulum.date(2026, 1, 1))

    captured = {}

    class _Job:
        def get_result(self) -> list:
            return []

    def _run(params: dict) -> _Job:
        captured.update(params)
        return _Job()

    monkeypatch.setattr(stream, "_run_job_to_completion", _run)
    list(stream.get_records(None))
    return captured


@pytest.mark.parametrize(
    ("breakdowns", "columns", "expected_fields"),
    [
        (["product_id"], ["ad_id", "product_id", "impressions"], ["ad_id", "impressions"]),
        (["age", "gender"], ["age", "ad_id", "gender"], ["ad_id"]),
        ([], ["ad_id", "impressions"], ["ad_id", "impressions"]),
        (["product_id"], ["ad_id", "impressions"], ["ad_id", "impressions"]),
    ],
)
def test_breakdowns_excluded_from_fields(
    monkeypatch: pytest.MonkeyPatch,
    breakdowns: list[str],
    columns: list[str],
    expected_fields: list[str],
) -> None:
    params = _capture_params(monkeypatch, breakdowns=breakdowns, columns=columns)
    assert params["fields"] == expected_fields
    assert params["breakdowns"] == breakdowns
