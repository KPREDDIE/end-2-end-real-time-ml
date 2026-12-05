from typing import Optional

import turboml as tb
from loguru import logger

from config import get_config
from tb_client import init_turboml

FEATURE_NAME = "my_sum_feat"

def create_datasets(
    transactions_dataset_name: str,
    labels_dataset_name: str,
    n_samples: Optional[int] = None,
) -> tuple[tb.OnlineDataset, tb.OnlineDataset]:
    """
    Pushes and initial set of (raw) data (transactions, labels) into the TurboML platform,
    as online datasets.

    Args:
        - transactions_dataset_name (str): Name of the transactions dataset in TurboML platform
        - labels_dataset_name (str): Name of the labels dataset in TurboML platform
        - n_samples (Optional[int]): If set, only the first `n_samples` rows are pushed

    Returns:
        - transactions (tb.OnlineDataset): TurboML OnlineDataset object for transactions
        - labels (tb.OnlineDataset): TurboML OnlineDataset object for labels
    """
    # Load the fraud detection datasets
    logger.info('Load fraud detection datasets into pandas')
    transactions_df = tb.datasets.FraudDetectionDatasetFeatures().df
    labels_df = tb.datasets.FraudDetectionDatasetLabels().df

    if n_samples is not None:
        logger.info(f"Subsample datasets to have {n_samples} samples")
        transactions_df = transactions_df.head(n_samples)
        labels_df = labels_df.head(n_samples)

    logger.info(f'transactions_df has {len(transactions_df)} rows')
    logger.info(f'labels_df has {len(labels_df)} rows')

    # Push datasets to TurboML platform
    logger.info('Push datasets to TurboML platform.')
    transactions = tb.OnlineDataset.from_pd(
        id=transactions_dataset_name,
        df=transactions_df,
        key_field="transactionID",
        load_if_exists=True,
    )
    labels = tb.OnlineDataset.from_pd(
        id=labels_dataset_name,
        df=labels_df,
        key_field="transactionID",
        load_if_exists=True,
    )
    logger.info('Successfully pushed transactions and labels datasets to TurboML platform!')

    return transactions, labels

def get_feature_names(transactions: tb.OnlineDataset) -> list[str]:
    """
    Returns list of materialized feature names for the given `transactions` dataset.

    Args:
        - transactions (tb.OnlineDataset): TurboML OnlineDataset object for transactions

    Returns:
        - list[str]: List of materialized feature names
    """
    return transactions.feature_engineering.get_materialized_features().columns.tolist()

def define_feature_engineering(
    transactions: tb.OnlineDataset, 
):
    """
    Defines the feature engineering pipeline that will be used to map this raw data into
    ML model features, that will be used to compute fresh predictions in real-time.

    """
    # We need to tell TurboML how to measure time, before we can do time-windows aggregations
    transactions.feature_engineering.register_timestamp(
        column_name="timestamp", format_type="epoch_seconds"
    )
    
    # Add feature definitions to the dataset, that will be used by the TurboML platform
    # to generate ML model features in real time from the datasets
    # In this case, a time-window aggregation feature is created, with total transaction volume
    if FEATURE_NAME in get_feature_names(transactions):
        logger.info('Feature "{}" already existed in the dataset. Nothing to do'.format(FEATURE_NAME))
        return
    
    logger.info('Add feature definitions to the dataset.')
    transactions.feature_engineering.create_aggregate_features(
        column_to_operate="transactionAmount",
        column_to_group="accountID",
        operation="SUM",
        new_feature_name=FEATURE_NAME,
        timestamp_column="timestamp",
        window_duration=24,
        window_unit="hours",
    )

    # Submit these feature definitions to the TurboML platform so that this can be
    # computed continuously for the input data stream.
    logger.info("Submit materialization job to the platform")
    transactions.feature_engineering.materialize_features([FEATURE_NAME])
    

def main() -> None:
    init_turboml()
    cfg = get_config()
    transactions, _labels = create_datasets(
        transactions_dataset_name=cfg.transactions_dataset_name,
        labels_dataset_name=cfg.labels_dataset_name,
        n_samples=100,
    )
    define_feature_engineering(transactions)


if __name__ == "__main__":
    main()
