import pandas as pd
import numpy as np
from pygments.styles import default


def Segmentation(data_RFM):
    segmentation = data_RFM.copy()
    segmentation = segmentation.assign(
        Segment = lambda x: np.select([
            (x["R"] >= 4) & (x["F"] >= 4) & (x["M"] >= 4),
            (x["R"] >= 3) & (x["F"] >= 4),
            (x["R"] <= 2) & (x["F"] >= 3) & (x["M"] >= 4),
            (x["R"] <= 2) & (x["F"] >= 3),
            (x["R"] >= 4) & ((x["F"] ==3) | (x["F"] == 2)),
            (x["R"] >= 4) & (x["F"] == 1),
            (x["R"] <= 2) & (x["F"] <= 2) & (x["M"] >= 4),
            (x["R"] <= 2) & (x["F"] <= 2) & (x["M"] <= 3),
            ],
            ["Champions", "Loyals","Can't Lose"," At Risk", "Promising", "New","Inactive High-Value","Hibernating" ],
            default = "Other",
        )

    )
