

import pandas as pd


def segment_stats(data_Segmentation: pd.DataFrame) -> pd.DataFrame:

    if data_Segmentation.empty:
        raise ValueError("Невозможно рассчитать статистику: таблица пуста.")

    required_columns = {"Segment", "R", "Recency", "Frequency", "Monetary"}
    missing_columns = required_columns.difference(data_Segmentation.columns)
    if missing_columns:
        raise ValueError(
            "Для статистики отсутствуют столбцы: "
            + ", ".join(sorted(missing_columns))
        )

    stats = data_Segmentation.groupby("Segment").agg(
        Customers=("Segment", "size"),
        Avg_Recency=("Recency", "mean"),
        Median_Recency=("Recency", "median"),
        Avg_Frequency=("Frequency", "mean"),
        Median_Frequency=("Frequency", "median"),
        Avg_Monetary=("Monetary", "mean"),
        Median_Monetary=("Monetary", "median"),
    )

    stats["Percentage"] = stats["Customers"] / len(data_Segmentation) * 100
    return stats.sort_values("Customers", ascending=False)
