import pandas as pd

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
