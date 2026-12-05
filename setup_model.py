import turboml as tb
from loguru import logger

from config import get_config
from tb_client import init_turboml


def setup_model(
    model_name: str,
    transactions_dataset_name: str,
    labels_dataset_name: str,
) -> None:
    """
    Deploys a streaming ML job. This means we define the model and push it to the TurboML platform.
    
    From that moment, the model is continuously

    - listening to new incoming transactions and generating predictions, that are saved
    into another online dataset (aka Kafka topic)
    
    - listening to new incoming labels (fraud/not-fraud) for each recent transaction.
    These pairs are used to incrementally adjust the model (aka incremental model training)
    Not all ML models support incremental training.

    Args:
        model_name (str): Name of the model in the TurboML platform
        transactions_dataset_name (str): Name of the online dataset where the model is listening to transactions.
        labels_dataset_name (str): Name of the online dataset where the model is listening to labels.

    Raises:
        Exception: anything raised by the platform during deployment, except the
        "model already exists" case, which is logged and treated as a no-op.
    """
    # Get the transactions and labels datasets from TurboML platform
    logger.info(f"Connect to transactions dataset {transactions_dataset_name}")
    transactions = tb.OnlineDataset.load(dataset_id=transactions_dataset_name)
    logger.info(f"Connect to labels dataset {labels_dataset_name}")
    labels = tb.OnlineDataset.load(dataset_id=labels_dataset_name)
    
    # Define the model
    model = tb.HoeffdingTreeClassifier(n_classes=2)
    # Here you can use play with other models. To check all the available models for
    # Supervised ML, you can use the following command:
    #   tb.ml_algorithms(have_labels=True)
    #
    # Alternatively, you can define your own model in Python
    # https://docs.turboml.com/wyo_models/native_python_model/
    #
    # and even train it on a batch of data, before pushing it to the platform
    # https://docs.turboml.com/wyo_models/batch_python_model/

    numerical_fields = [
        "transactionAmount",
        "localHour",
        "my_sum_feat",
    ]
    categorical_fields = [
        "digitalItemCount",
        "physicalItemCount",
        "isProxyIP",
    ]
    features = transactions.get_model_inputs(
        numerical_fields=numerical_fields,
        categorical_fields=categorical_fields
    )
    label = labels.get_model_labels(label_field="is_fraud")

    logger.info(f"Try to deploy model {model_name} to platform")
    try:
        deployed_model = model.deploy(model_name, input=features, labels=label)
    except Exception as e:
        # The SDK raises when a model with this name is already deployed. Anything
        # else is a real failure, so we re-raise instead of swallowing it.
        if "already exist" in str(e).lower():
            logger.warning(
                f"Model '{model_name}' already exists on the platform; skipping deploy. "
                "Change MODEL_NAME (see config.py / .env) to deploy a new one."
            )
            return
        raise
    logger.info(f"Deployment of {model_name} completed!")
    logger.info(f"Model endpoints: {deployed_model.get_endpoints()}")


def main() -> None:
    init_turboml()
    cfg = get_config()
    setup_model(
        model_name=cfg.model_name,
        transactions_dataset_name=cfg.transactions_dataset_name,
        labels_dataset_name=cfg.labels_dataset_name,
    )


if __name__ == "__main__":
    main()
