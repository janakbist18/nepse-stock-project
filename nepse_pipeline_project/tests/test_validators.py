import pandas as pd

from nepse_pipeline.validators import validate_index_history


def test_validate_index_history_counts_duplicates():
    df = pd.DataFrame(
        {
            "trade_date": ["2026-04-01", "2026-04-01"],
            "close": [2700, 2700],
        }
    )
    report = validate_index_history(df)
    assert report.rows == 2
    assert report.duplicate_dates == 1
