import pandas as pd

def load_xls(filename):
    data = pd.read_excel(filename, engine='calamine')
    return data
def clean_data(data):
    current_data = load_xls("data/Online Retail.xlsx")
    current_data_cleared = current_data.drop_duplicates().dropna(subset="CustomerID")
    zero_free = current_data_cleared.loc[current_data_cleared["UnitPrice"] == 0, "InvoiceNo"].unique()
    checked = (current_data_cleared[current_data_cleared["InvoiceNo"].isin(zero_free)].groupby("InvoiceNo").agg(
        paid=("UnitPrice", lambda x: (x > 0).sum())
    ))
    unpaid = checked.loc[(checked["paid"] == 0)].index
    current_data_cleared = current_data_cleared.drop(
        current_data_cleared.loc[current_data_cleared["InvoiceNo"].isin(unpaid)].index)
    return current_data_cleared