# Student usage guide

## 0. Prerequisites
- Docker Desktop (running) and VS Code with the *Dev Containers* extension **or** Python 3.11 with `venv` (offline tests only)
- A TurboML workspace: backend URL + API key (from your TurboML dashboard)
- ~2 GB free disk for the devcontainer image (`--platform=linux/amd64`; on Apple Silicon it runs under emulation, so it is slower)

## 1. Choose ONE environment

### A. Devcontainer (recommended; the SDK is pre-installed)
1. `git clone https://github.com/KPREDDIE/end-2-end-real-time-ml` and open the folder in VS Code.
2. Command palette -> **Dev Containers: Reopen in Container**. First start downloads the image (minutes).
3. In the container terminal: `make check-turbo-ml-installation` should print `turboml OK`.

### B. Local virtualenv (no TurboML SDK)
The TurboML SDK (`turboml-sdk` on PyPI, Python 3.11 only) needs conda/pixi native libraries, so a plain pip venv
cannot run `make feature-pipeline` / `model` / `live-data`. Use it for the offline smoke tests and editing only.
```bash
python3 -m venv .venv && source .venv/bin/activate
make install        # pinned core deps + pytest
make smoke          # works without the SDK; import tests skip

```

## 2. Configure credentials
```bash
cp .env.example .env
```
Edit `.env`:
```
TURBOML_BACKEND_URL="https://<your-backend>"
TURBOML_API_KEY="<your-key>"
# optional overrides
# MODEL_NAME="fraud_detection_model_2"
# TRANSACTIONS_DATASET_NAME="qs_transactions"
# LABELS_DATASET_NAME="qs_transaction_labels"
```
`.env` is git-ignored. Never commit it. Environment variables override `.env`.

## 3. Run the course

| Step | Command | Expected result |
|---|---|---|
| Sanity check | `make smoke` | all tests pass (import tests skip if the SDK is missing) |
| Feature pipeline | `make feature-pipeline` | 2 datasets + feature `my_sum_feat` appear in the dashboard |
| Deploy model | `make model` | log line `Deployment of <name> completed!` and the model endpoints |
| Stream live data | `make live-data` | progress bar; model outputs and metrics update in the dashboard |
| Everything | `make all` | the three steps above, in order |
| Live smoke test | `make smoke-live` | feature pipeline + model deploy pass under a throwaway model name |

All commands are idempotent: re-running `make feature-pipeline` reuses existing datasets, and `make model`
skips (with a warning) if the model name already exists. To deploy another model, change `MODEL_NAME`.

## 4. Troubleshooting

| Symptom | Likely cause / fix |
|---|---|
| `ValidationError ... turboml_backend_url Field required` | `.env` missing or not in the directory you run `make` from |
| `ModuleNotFoundError: turboml` | SDK not installed: use the devcontainer (a pip venv cannot run it) |
| `make docker-smoke` cannot reach PyPI | add `--network host` / proxy settings to the docker command |
| 401/403 from the backend | wrong or expired API key / URL; copy it again from the dashboard |
| `Model ... already exists` warning | expected on re-run; set a new `MODEL_NAME` |
| Devcontainer will not start on Apple Silicon | enable Rosetta/emulation in Docker Desktop; first start is slow |
| `make: python: not found` | run `make PYTHON=python3 <target>` |
| `ImportError: turboml.common.api` | SDK internals changed; `upload_df_to_online_dataset` in `generate_live_data.py` is the only user: see the SDK docs for the dataset upload method |

## 5. Exercises
1. Add a second aggregate feature (e.g. `COUNT` of transactions per account over 1 hour) in `define_feature_engineering` and feed it to the model.
2. Replace `HoeffdingTreeClassifier` with another model (`tb.ml_algorithms(have_labels=True)` lists them) and compare in the dashboard (see README step 8).
3. Replace the simulated stream with a real connector (see [RESOURCES.md](./RESOURCES.md)).

## 6. Where things live
```
config.py                 settings (names + secrets), lazy get_config()
tb_client.py              the one place that calls tb.init()
setup_feature_pipeline.py datasets + feature engineering
setup_model.py            model definition + deployment
generate_live_data.py     simulated live stream
tests/test_smoke.py       the three smoke tests
scripts/check_links.py    doc link checker
```
