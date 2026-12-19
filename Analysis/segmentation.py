

import numpy as np
import pandas as pd


def Segmentation(data_RFM: pd.DataFrame) -> pd.DataFrame:
    if data_RFM.empty:
        raise ValueError("Нельзя выполнить сегментацию пустой таблицы RFM.")

    segmentation = data_RFM.copy()
    segmentation["Segment"] = np.select(
        [
            (segmentation["R"] >= 4) & (segmentation["F"] >= 4) & (segmentation["M"] >= 4),
            (segmentation["R"] >= 3) & (segmentation["F"] >= 4),
            (segmentation["R"] <= 2) & (segmentation["F"] >= 3) & (segmentation["M"] >= 4),
            (segmentation["R"] <= 2) & (segmentation["F"] >= 3),
            (segmentation["R"] >= 4) & segmentation["F"].isin([2, 3]),
            (segmentation["R"] >= 4) & (segmentation["F"] == 1),
            (segmentation["R"] <= 2) & (segmentation["F"] <= 2) & (segmentation["M"] >= 4),
            (segmentation["R"] <= 2) & (segmentation["F"] <= 2) & (segmentation["M"] <= 3),
        ],
        [
            "Champions",
            "Loyals",
            "Can't Lose",
            "At Risk",
            "Promising",
            "New",
            "Inactive High-Value",
            "Hibernating",
        ],
        default="Middle Recency",
    )

    return segmentation
