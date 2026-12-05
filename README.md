<div align="center">
    <h1>Let's build an end-2-end real time ML system</h1>
    <h3><i>"If I have seen further it is by standing on the shoulders of <s>Giants</s> <a href="https://turboml.com/">TurboML</a>"</i></h3>
<h4>― Isaac Newton</h4>
<img src="./media/newton.png" width='250' />
</div>

### Table of contents

- [What is this repo about?](#what-is-this-repo-about)
- [Quick start](#quick-start)
- [The problem](#the-problem)
- [The solution](#the-solution)
- [Steps](#steps)
- [Smoke tests](#smoke-tests)
- [Further reading](#further-reading)

## What is this repo about?

An end-2-end example of a real-time ML system that predicts credit card fraud, built on the
**[TurboML platform](https://turboml.com/)**. You will ingest streaming transactions, compute
real-time features, deploy an incrementally-trained model and monitor it.

Adapt it to crypto price prediction, click-through-rate prediction, anomaly detection, or any problem
where models must adapt quickly to changing patterns.

| | |
|---|---|
| **Audience** | Python developers / data & MLOps engineers; no prior streaming knowledge needed |
| **Time** | ~1-2 hours |
| **You need** | Docker + VS Code (Python 3.11 inside the devcontainer), and a TurboML workspace URL + API key (the offline smoke tests need neither) |
| **Guides** | [USAGE.md](./USAGE.md) (step-by-step, troubleshooting, exercises) - [RESOURCES.md](./RESOURCES.md) (further training) |

> **Heads-up:** all code talks to a hosted TurboML backend, so you need your own credentials. Check
> availability and pricing at [turboml.com](https://turboml.com/) before you start.

## Quick start

```bash
git clone https://github.com/KPREDDIE/end-2-end-real-time-ml && cd end-2-end-real-time-ml
cp .env.example .env          # then edit .env with your TurboML URL + API key
make install                  # pinned core deps (not needed inside the devcontainer; it ships the TurboML SDK)
make smoke                    # offline sanity check, no credentials needed
make all                      # feature pipeline -> model -> live data
```

Run `make help` to list every target.

## The problem

Every time your credit card is used online by someone (hopefully you), your card issuer has to check whether the transaction is legitimate.

Behind the scenes, your credit card issuer (e.g. Visa, Mastercard, etc.) runs a real time ML system, that

1. Ingests the transaction data

    <img src="./media/step_1_ingest_raw_data.png" width='500' />

2. Enriches the data with additional features (aka feature engineering).

    <img src="./media/step_2_feature_engineering.png" width='500' />

3. Pipes these feature into a Machine Learning model. In this case, a classification model that outputs a fraud score. If the score
is above a certain threshold, the transaction is flagged as a fraud.

    <img src="./media/step_3_scoring_with_model.png" width='500' />

4. Serves these scores and flags to downstream services, so they can act accordingly, for example:
    - Block the transaction
    - Ban the card
    - Send an SMS alert to the user
    
    <img src="./media/step_4_serving_scores.png" width='500' />

The system is modular, so different feature engineering logic and models can be applied for the same incoming data.
This way their internal Data Science teams can do things like:

- Experiment with different feature engineering logic
- Experiment with different model architectures
- Compare the performance of different models, for safe deployments.
- Monitor the model performance over time
- Retrain the model incrementally on new data, to quickly adapt to changing fraud patterns.

But the thing is, building the underlying MLOps platform that supports these workflows is no piece of cake.

So the question is:
> How do you build a production-ready ML system, without having to build from scratch such a platform?

And here is when TurboML comes to the rescue!


## The solution

We will build on top of [Turbo ML](https://turboml.com/), a real time ML platform that allows you to quickly
build production-ready real time ML systems.

The idea is simple (and brilliant).

We define the business logic in Python, including
- data sources
- feature engineering logic
- model training and evaluation metrics

and TurboML handles all the infrastructure and low-level details to bring this logic to life.

So you go from idea to production at light speed.


## Steps

Full instructions, expected output and troubleshooting are in **[USAGE.md](./USAGE.md)**. In short:

1. **Install the tools** - [Docker](https://docs.docker.com/desktop/), [VS Code](https://code.visualstudio.com/) with the [Dev Containers extension](https://code.visualstudio.com/docs/remote/containers) (or a local Python virtualenv).
2. **Open the dev environment** - the repo ships a [devcontainer](./.devcontainer/devcontainer.json) based on the official TurboML SDK image, so the SDK comes pre-installed. In VS Code run `Dev Containers: Reopen in Container`.

   ![reopen in container](./media/reopen_in_container.png)

   Verify with `uname -a`; you should see a Linux kernel line (the container is just another Docker container, visible in Docker Desktop).
3. **Set your TurboML credentials** - `cp .env.example .env` and fill in `TURBOML_BACKEND_URL` and `TURBOML_API_KEY`.

   ![credentials](./media/credentials.png)

### 4. Create a feature pipeline

This is the first pipeline you need to build a real time ML system.

To do this in TurboML, you first need to create a dataset object for your

- **features** -> set of variables you use to generate predictions, and

- **labels** -> target variable you want to predict

This is what the `create_datasets` function does.

```python
# setup_feature_pipeline.py
transactions, labels = create_datasets(
    transactions_dataset_name=cfg.transactions_dataset_name,
    labels_dataset_name=cfg.labels_dataset_name,
    n_samples=100,
)
```

Once you have the dataset objects, you can define the feature engineering logic you want to apply on top of them:

```python
# setup_feature_pipeline.py
define_feature_engineering(transactions)
```

All this logic is encapsulated in the `setup_feature_pipeline.py` file, that you can run with the following command:

```bash
make feature-pipeline
```

After running this command, you should see 2 feature groups in your dashboard:

![feature groups](./media/feature_groups.png)


### 5. Define and deploy a Machine Learning model

Fraud patterns are not static, but evolve over time. Fraudsters are always coming up with new ways to defraud credit card companies, so your ML system needs to adapt
to these changes, to keep up with the latest fraud trends.

To accomplish this, you typically need to:

- Use historical data to train a good initial model. This is often called, offline training.

- Deploy this model either as a streaming job, or as a REST API, so it can start making predictions on new data.

- Add monitoring to the model, so you can detect if it's performing poorly.

- Update the model parameters incrementally as new pairs (input, label) come in. This technique is called online training, or incremental training. The updated model needs to be redeployed frequently, to keep up with the latest fraud trends.

With TurboML, you save yourself the hassle of building all this infrastructure from scratch.

Instead, you define the model training logic in Python, using the features and labels we created in the previous step, and TurboML will take care of

- Deploying the model either as a streaming job, or as a REST API
- Monitoring the model performance
- Updating the model parameters incrementally

All this is encapsulated in the `setup_model.py` file, that you can run with the following command:

```bash
make model
```

After running this command, you should see the model deployed in your dashboard:

![model deployed](./media/model.png)


### 6. Generate live predictions

Let's put our model to work. Let's start generating live data of transactions and labels, and see how the model performs.

I created a `generate_live_data.py` script to generate live data. This script samples historical data to simulate a live stream of transactions and labels, and pushes them to the online datasets we created in the previous steps.

```bash
make live-data
```

> **What about real-world data?**
> 
> In a real-world scenario, this data would come from your data sources, for example a Kafka topic or a database table.
> 
> These are called `Connectors` in the TurboML platform.
> 
> ![connectors](./media/connectors.png)

### 7. Model monitoring

After running the previous command, you can check the model performance on the dashboard:

![model performance](./media/model_outputs.png)


### 8. Model comparison

Typically, you will want to compare the performance of different models, to see which one performs better.

You can easily do this by:

- Setting a new name, e.g. `MODEL_NAME=fraud_detection_model_2` in your `.env` (or editing the default in `config.py`)
- Running `make model` again
- Comparing the performance of the new model with the old one on the TurboML dashboard.


## Smoke tests

Three smoke tests (`tests/test_smoke.py`) tell you quickly whether your setup works:

| # | Command | Needs credentials? | Checks |
|---|---|---|---|
| 1 | `make smoke` | no | config loads; all scripts import (needs the SDK for the import part) |
| 2 | `make smoke` | no | the live-stream simulator batches correctly and does not mutate its input |
| 3 | `make smoke-live` | **yes** | feature pipeline and model deployment succeed against your workspace |

## Now it is your turn

Get a [TurboML](https://turboml.com/) workspace and build your own end-2-end real time ML system.

- You can build on top of this example, for example, trying to improve the accuracy of the system with further feature engineering and model tuning.

or

- You can build your own end-2-end real time ML system, by plugging in your own real time data source.

BOOM!

## Further reading

See [RESOURCES.md](./RESOURCES.md) for TurboML docs, online-learning, MLOps and streaming material.

## Wanna learn more Real World ML/MLOps?
Subscribe for free to my newsletter to get notified when I publish new articles and courses:

👉👉🏻👉🏼👉🏽👉🏾👉🏿 [Subscribe](https://paulabartabajo.substack.com/)

👉👉🏻👉🏼👉🏽👉🏾👉🏿 [Courses](https://www.realworldml.net/courses)