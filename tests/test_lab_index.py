"""Regression coverage for finite-window exponential weighting."""
from datetime import date

import pytest

import preprocess


def test_monthly_ema_normalizes_release_months_and_calendar_gaps():
    scores = [("2026-04", 80), ("2026-01", 0), ("2026-07", 20), ("2026-01", 100)]
    series = preprocess._monthly_ema_series(scores)

    assert [month for month, _ in series] == ["2026-01", "2026-04", "2026-07"]
    assert [value for _, value in series] == pytest.approx([
        50,
        (0.5 * 50 + 80) / 1.5,
        (0.25 * 50 + 0.5 * 80 + 20) / 1.75,
    ])
    assert preprocess._monthly_ema_series([]) == []


def test_lab_and_domain_index_use_the_same_anchored_window(monkeypatch):
    class FixedDate(date):
        @classmethod
        def today(cls):
            return cls(2026, 12, 27)

    monkeypatch.setattr(preprocess, "date", FixedDate)
    releases = [
        ("early", "eligible", "2026-03-14", 100),
        ("boundary", "eligible", "2026-03-15", 0),
        ("middle", "eligible", "2026-06-15", 0),
        ("latest", "eligible", "2026-09-15", 100),
        ("inactive", "inactive", "2026-05-25", 100),
    ]
    metadata = {
        model: {"creator": lab, "release_date": day} for model, lab, day, _ in releases
    }
    models = [
        {"model": model, "pct_complete_overall": score}
        for model, _, _, score in releases
    ]
    model_themes = {
        model: {"theme": {"domain": "One domain", "c": 100, "k": score}}
        for model, _, _, score in releases
    }

    standing, = preprocess.compute_lab_standings(models, metadata)["standings"]
    assert standing["lab"] == "eligible"
    assert standing["models_in_window"] == 3
    assert standing["window_start"] == "2026-03-15"
    assert standing["window_end"] == "2026-09-15"
    assert standing["peak_score"] == 100
    assert standing["consistency"] == pytest.approx(100 / (0.25 + 0.5 + 1))

    indexes, _, _ = preprocess.compute_lab_domain_indexes(models, metadata, model_themes)
    assert set(indexes) == {"eligible"}
    assert indexes["eligible"]["One domain"] == pytest.approx(standing["consistency"])
