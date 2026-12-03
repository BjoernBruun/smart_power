import datetime as dt
import os
import pandas as pd


header_rename_map = {
    "MålepunktsID": "Metering_point_ID",
    "Fra_dato": "From_date",
    "Til_dato": "To_date",
    "Mængde": "Volume",
    "Måleenhed": "Measuring_unit",
    "Kvalitet": "Quality",
    "Type": "Type",
    "Målepunktstype_Kode": "Metering_point_type_Code",
    "Målepunktstype": "Metering_point_type",
}

measuring_point_type_codes = {
    "D06", "Leveret til net",
    "D07", "Forbrug fra net",
    "D14", "Bruttoforbrug elvarme",
    "D15", "Nettoforbrug",
    "E17", "Forbrugsmålepunkt",
    "E18", "Produktionsmålepunkt",
    "E20", "Udvekslingsmålepunkt",
}


def read_xlsx(file_path:str) -> pd.DataFrame:

    # Check if file exist
    if not os.path.exists(file_path):
        raise FileNotFoundError(file_path)

    # Read file into Pandas DataFrame
    df = pd.read_excel(file_path)

    # Rename columns
    df = df.rename(header_rename_map, axis='columns')

    return df


def get_info(el_overblik:pd.DataFrame):

    # Days, total kWh, start_date, end_date, interval
    df = el_overblik.copy().sort_values(by=["From_date"])

    for name, group in df.groupby(by=["Metering_point_type"]):

        # Date stuff
        date_start = df.From_date.iloc[0]
        date_end = df.From_date.iloc[-1]
        days = (date_end-date_start).days

        # Consumptions / productions
        total_kwh = group.Volume.sum()

        # Interval
        median = group.From_date.diff().median()

        print("------------------------------------")
        print(name)
        print(f"Duration: {days} days")
        print(f"Date start: {date_start} - end: {date_end}")
        print(f"Consumed/produced: {total_kwh:.2f} kWh")
        print(f"Sampling res.: {median}")
        print("------------------------------------")
        print("\n")
