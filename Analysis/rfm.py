import pandas as pd
import numpy as np
def create_RFM(data_cleared):
    current_data_cleared = data_cleared.copy()
    current_data_clr_pricing = current_data_cleared.assign(Total_Price=lambda x: x['Quantity'] * x['UnitPrice'])
    cancelled = current_data_clr_pricing["InvoiceNo"].astype(str).str.startswith("C")
    total_sum = current_data_clr_pricing['Total_Price'].sum()
    ref_date = current_data_cleared["InvoiceDate"].max().normalize() + pd.Timedelta(days=1)
    current_data_RFM = current_data_clr_pricing.loc[~cancelled].groupby("CustomerID").agg(
        Recency=("InvoiceDate", lambda x: (ref_date - x.max().normalize()).days),
        Frequency=("InvoiceNo", "nunique"),
    )
    monetary = current_data_clr_pricing.groupby("CustomerID")["Total_Price"].sum().rename("Monetary")
    current_data_RFM = current_data_RFM.join(monetary, how="left")
    n_bad = (current_data_RFM["Monetary"] <= 0).sum()
    current_data_RFM = current_data_RFM[current_data_RFM["Monetary"] > 0].copy()
    return current_data_RFM
def analyse_RFM(data_RFM):
    current_data_RFM = data_RFM.copy()
    import numpy as np

    RFM = current_data_RFM.assign(
        R=lambda x: np.select(
            [
                x["Recency"] <= x["Recency"].quantile(0.2),
                x["Recency"] <= x["Recency"].quantile(0.4),
                x["Recency"] <= x["Recency"].quantile(0.6),
                x["Recency"] <= x["Recency"].quantile(0.8),
            ],
            [5, 4, 3, 2],
            default=1,
        )
    )
    RFM = RFM.assign(
        F=lambda x: np.select(
            [
                x["Frequency"] <= 1,
                (x["Frequency"] >= 2) & (x["Frequency"] <= 4),
                (x["Frequency"] >= 5) & (x["Frequency"] <= 7),
               (x["Frequency"] >= 8) & (x["Frequency"] <= 12),
            ],
            [1,2,3,4],
            default=5,

    ))
    RFM = RFM.assign(
        M=lambda x: np.select(
            [
                x["Monetary"] <= x["Monetary"].quantile(0.2),
                x["Monetary"] <= x["Monetary"].quantile(0.4),
                x["Monetary"] <= x["Monetary"].quantile(0.6),
                x["Monetary"] <= x["Monetary"].quantile(0.8),
            ],
            [1, 2, 3, 4],
            default=5,
        )

    )
    RFM = RFM.assign(
        RFM_Code=lambda x: x[["R", "F", "M"]].astype(str).agg("".join, axis=1),
        RFM_Total=lambda x: x[["R", "F", "M"]].sum(axis=1)
    )
    return RFM
