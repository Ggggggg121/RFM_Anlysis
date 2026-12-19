
import pandas as pd
def load_xls(filename) :
    return pd.read_excel(filename, engine="calamine")


def clean_data(data):
    if data.empty:
        raise ValueError("Исходный файл не содержит данных.")
    current_data_cleared = data.drop_duplicates().dropna(subset=["CustomerID"]).copy()
    zero_price_invoices = current_data_cleared.loc[
        current_data_cleared["UnitPrice"] == 0, "InvoiceNo"
    ].unique()
    zero_free = current_data_cleared.loc[current_data_cleared["UnitPrice"] == 0, "InvoiceNo"].unique()
    checked = (current_data_cleared[current_data_cleared["InvoiceNo"].isin(zero_free)].groupby("InvoiceNo").agg(
        paid=("UnitPrice", lambda x: (x > 0).sum())
    ))
    unpaid = checked.loc[(checked["paid"] == 0)].index
    current_data_cleared = current_data_cleared.drop(
        current_data_cleared.loc[current_data_cleared["InvoiceNo"].isin(unpaid)].index)

    return current_data_cleared
