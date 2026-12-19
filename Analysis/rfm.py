
import numpy as np
import pandas as pd


def create_RFM(data_cleared: pd.DataFrame) -> pd.DataFrame:

    if data_cleared.empty:
        raise ValueError("После очистки данных не осталось строк.")

    required_columns = {
        "InvoiceNo", "CustomerID", "InvoiceDate", "Quantity", "UnitPrice"
    }
    missing_columns = required_columns.difference(data_cleared.columns)
    if missing_columns:
        raise ValueError(
            "Для расчёта RFM отсутствуют столбцы: "
            + ", ".join(sorted(missing_columns))
        )

    data = data_cleared.copy()
    data["InvoiceDate"] = pd.to_datetime(data["InvoiceDate"], errors="coerce")
    data = data.dropna(subset=["InvoiceDate"])
    if data.empty:
        raise ValueError("Не удалось определить даты операций в исходном файле.")

    data = data.assign(Total_Price=lambda frame: frame["Quantity"] * frame["UnitPrice"])
    cancelled = data["InvoiceNo"].astype(str).str.startswith("C")

    reference_date = data["InvoiceDate"].max().normalize() + pd.Timedelta(days=1)

    rfm = (
        data.loc[~cancelled]
        .groupby("CustomerID")
        .agg(
            Recency=(
                "InvoiceDate",
                lambda dates: (reference_date - dates.max().normalize()).days,
            ),
            Frequency=("InvoiceNo", "nunique"),
        )
    )

    monetary = (
        data.groupby("CustomerID")["Total_Price"]
        .sum()
        .rename("Monetary")
    )
    rfm = rfm.join(monetary, how="left")
    rfm["Monetary"] = rfm["Monetary"].round(2)

    rfm = rfm.loc[rfm["Monetary"] > 0].copy()

    if rfm.empty:
        raise ValueError("После расчёта Monetary не осталось клиентов с положительным значением.")

    return rfm


def analyse_RFM(data_RFM: pd.DataFrame) -> pd.DataFrame:
    if data_RFM.empty:
        raise ValueError("Таблица RFM пуста.")

    rfm = data_RFM.copy()

    recency_quantiles = [rfm["Recency"].quantile(q) for q in (0.2, 0.4, 0.6, 0.8)]
    monetary_quantiles = [rfm["Monetary"].quantile(q) for q in (0.2, 0.4, 0.6, 0.8)]

    rfm = rfm.assign(
        R=lambda frame: np.select(
            [
                frame["Recency"] <= recency_quantiles[0],
                frame["Recency"] <= recency_quantiles[1],
                frame["Recency"] <= recency_quantiles[2],
                frame["Recency"] <= recency_quantiles[3],
            ],
            [5, 4, 3, 2],
            default=1,
        ),
        F=lambda frame: np.select(
            [
                frame["Frequency"] == 1,
                (frame["Frequency"] >= 2) & (frame["Frequency"] <= 4),
                (frame["Frequency"] >= 5) & (frame["Frequency"] <= 7),
                (frame["Frequency"] >= 8) & (frame["Frequency"] <= 12),
            ],
            [1, 2, 3, 4],
            default=5,
        ),
        M=lambda frame: np.select(
            [
                frame["Monetary"] <= monetary_quantiles[0],
                frame["Monetary"] <= monetary_quantiles[1],
                frame["Monetary"] <= monetary_quantiles[2],
                frame["Monetary"] <= monetary_quantiles[3],
            ],
            [1, 2, 3, 4],
            default=5,
        ),
    )

    rfm = rfm.assign(
        RFM_Code=lambda frame: frame[["R", "F", "M"]].astype(str).agg("".join, axis=1),
        RFM_Total=lambda frame: frame[["R", "F", "M"]].sum(axis=1),
    )
    return rfm
