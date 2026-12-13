from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parents[1]))

from ingest import _synthetic, _validate
from features import engineer, FEATURES


def test_validation_bounds():
    frame = _validate(_synthetic(100))
    assert len(frame) == 100
    assert frame["relative_humidity_pct"].between(0, 100).all()


def test_features_and_targets(tmp_path):
    source = tmp_path / "input.csv"
    _synthetic(200).to_csv(source, index=False)
    result = engineer(source)
    assert set(FEATURES).issubset(result.columns)
    assert result["thdi_72h"].between(0, 72).all()
    assert result["prw"].between(0.1, 1.0).all()

