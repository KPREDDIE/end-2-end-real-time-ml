# Training resources

> **Link status (2026-12-05):** compiled in a network-restricted sandbox, so most links could **not** be
> fetched live. Entries are tagged **found** (seen in search results) or **well-known** (not re-checked).
> Before relying on them run `python scripts/check_links.py RESOURCES.md` from a normal connection.
> The TurboML docs were last indexed long ago; if a page moved, start from <https://docs.turboml.com/quickstart/>.

## 1. TurboML (the platform used in this course)
| Resource | Why it matters | Status |
|---|---|---|
| [Quickstart](https://docs.turboml.com/quickstart/) | Datasets, push vs pull ingestion, first deployment | found |
| [Native Python models](https://docs.turboml.com/wyo_models/native_python_model/) | Write your own streaming model (`learn_one` / `predict_one`) | found |
| [Batch Python model](https://docs.turboml.com/wyo_models/batch_python_model/) | Pre-train offline, then deploy | found |
| [Ensembling Python models](https://docs.turboml.com/wyo_models/ensemble_python_model/) | Combine models | found |
| [Complex streaming features (Ibis)](https://docs.turboml.com/feature_engineering/advanced/ibis_feature_engineering/) | Beyond the one aggregate used here | found |
| [Model explanations](https://docs.turboml.com/post_deployment_ml/model_explanations/) | Post-deployment explainability | found |
| [Adaptive LightGBM](https://docs.turboml.com/general_purpose/adaptivelgbm/) | A stronger model to try in Exercise 2 | found |
| [ONNX / scikit-learn models](https://docs.turboml.com/byo_models/onnx_sklearn/) | Bring your own model, add metrics | found |
| [TurboML demos](https://github.com/TurboML-Inc/demos) | Official example notebooks | found |
| [TurboML site](https://turboml.com/) | Sign-up and pricing. **Free sign-up could not be confirmed**; check before the course starts | found |

## 2. Real World ML (the author's material)
- [Newsletter: Let's build a real-time ML system](https://paulabartabajo.substack.com/p/lets-build-a-real-time-ml-system-efb) - found
- [Real-time feature engineering](https://paulabartabajo.substack.com/p/real-time-feature-engineering) - found
- [How to deploy ML models to production?](https://paulabartabajo.substack.com/p/how-to-deploy-ml-models-to-production) - found
- [Upstream course repo](https://github.com/Paulescu/end-2-end-real-time-ml) - found

## 3. Online / incremental learning (platform-independent)
- [River docs](https://riverml.xyz/) - the library family behind Hoeffding trees; **local fallback** if TurboML is unavailable - well-known
- [HoeffdingTreeClassifier API](https://riverml.xyz/latest/api/tree/HoeffdingTreeClassifier/) - well-known

## 4. MLOps and monitoring
- [Google: Practitioners Guide to MLOps](https://cloud.google.com/resources/mlops-whitepaper) - verified reachable (email form)
- [Made With ML](https://madewithml.com/) - well-known
- [Evidently docs](https://docs.evidentlyai.com/) - drift and model monitoring - well-known
- [Feast docs](https://docs.feast.dev/) - feature stores - well-known

## 5. Streaming basics
- [Apache Kafka docs](https://kafka.apache.org/documentation/) - well-known
- [Redpanda docs](https://docs.redpanda.com/) - well-known
- [Stream processing for data scientists (Chip Huyen)](https://huyenchip.com/2022/08/03/stream-processing-for-data-scientists.html) - well-known

## 6. Tooling used by this repo
- [Dev Containers](https://containers.dev/) - well-known
- [Docker docs](https://docs.docker.com/) - well-known
- [uv](https://docs.astral.sh/uv/) - fast Python package manager - well-known
- [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/) - how `config.py` works - well-known
