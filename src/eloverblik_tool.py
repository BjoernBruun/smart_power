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



def import_excel(file_path:str) -> pd.DataFrame:
    # Check if file exist
    if not os.path.exists(file_path):
        raise FileNotFoundError(file_path)
    
    # Read file into Pandas DataFrame
    df = pd.read_excel(file_path)
    
    # Rename columns
    return df.rename(header_rename_map, axis='columns')



def get_info(el_overblik:pd.DataFrame):

    # Days, total kWh, start_date, end_date, interval
    df = el_overblik.copy().sort_values(by=["From_date"])

    for name, group in df.groupby(by=["Metering_point_type", "Metering_point_type_Code"]):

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
        print(f"Date start: {date_start.date()} - end: {date_end.date()}")
        print(f"Consumed/produced: {total_kwh:.2f} kWh")
        print(f"Sampling res.: {median}")
        print("------------------------------------")
        print("\n")

        return None



class ElOverblik:
    def __init__(self, el_overblik:pd.DataFrame):
        self.df = el_overblik
        

    @classmethod
    def from_excel(cls, file_path:str) -> ElOverblik:

        return cls(import_excel(file_path))


    @classmethod
    def from_csv(cls, file_path:str) -> ElOverblik:

        raise NotImplementedError


    def get_mptc(self) -> None:
        """Prints available Metering Point Type Code"""

        for mpt, mptc in zip(self.df["Metering_point_type"].unique(), self.df["Metering_point_type_Code"].unique()):
            print(f"{mptc}{':':3} {mpt}")


        return None
            
