"""Smoke tests for the course repo.

Smoke 1 (offline)  - config loads, every script imports.
Smoke 2 (offline)  - live-stream simulator logic is correct and side-effect free.
Smoke 3 (live)     - end-to-end against a real TurboML workspace; auto-skipped
                     unless TURBOML_BACKEND_URL / TURBOML_API_KEY are really set.
Run:  make smoke        (1+2)      make smoke-live   (3, needs credentials)
"""
import importlib
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

SCRIPTS = ["config", "tb_client", "setup_feature_pipeline", "setup_model", "generate_live_data"]


@pytest.fixture(autouse=True)
def dummy_env(monkeypatch, request):
    if "live" in request.keywords:
        return
    monkeypatch.setenv("TURBOML_BACKEND_URL", "http://localhost:0")
    monkeypatch.setenv("TURBOML_API_KEY", "dummy")
    import config
    config.get_config.cache_clear()


def test_smoke1_config_loads():
    from config import get_config
    cfg = get_config()
    assert cfg.model_name and cfg.transactions_dataset_name and cfg.labels_dataset_name
    assert cfg.turboml_api_key == "dummy"


@pytest.mark.parametrize("module", SCRIPTS)
def test_smoke1_module_imports(module):
    pytest.importorskip("turboml", reason="TurboML SDK not installed (run `make install`)")
    importlib.import_module(module)


def test_smoke2_stream_simulator():
    pd = pytest.importorskip("pandas")
    # generate_live_data imports turboml lazily, so this works without the SDK
    from generate_live_data import simulate_live_stream

    df = pd.DataFrame({"timestamp": range(10), "x": range(10)})
    batches = list(simulate_live_stream(df, batch_size=4, sleep_sec=0, from_timestamp_sec=1000))
    assert [len(b) for b in batches] == [4, 4, 2]
    assert batches[0]["timestamp"].tolist() == [1000, 1001, 1002, 1003]
    assert df["timestamp"].tolist() == list(range(10)), "source frame must not be mutated"


@pytest.mark.live
@pytest.mark.skipif(
    not (os.getenv("TURBOML_API_KEY") and "YOUR_" not in os.getenv("TURBOML_API_KEY", "YOUR_")),
    reason="needs real TURBOML_* credentials",
)
def test_smoke3_live_end_to_end():
    env = {**os.environ, "MODEL_NAME": f"smoke_{os.getpid()}"}
    for target in ("feature-pipeline", "model"):
        r = subprocess.run(["make", target], cwd=ROOT, env=env, capture_output=True, text=True, timeout=600)
        assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
