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
    "D06": "Leveret til net",
    "D07": "Forbrug fra net",
    "D14": "Bruttoforbrug elvarme",
    "D15": "Nettoforbrug",
    "E17": "Forbrugsmålepunkt",
    "E18": "Produktionsmålepunkt",
    "E20": "Udvekslingsmålepunkt",
}



class ElOverblik:
    def __init__(self, el_overblik:pd.DataFrame, file_name:str):
        self.data = el_overblik
        self.file_name = file_name


    def __str__(self):
        """
        Summary of the loaded file
        
        - Data from
        - Start date
        - End date
        - <metering_point_type_ID>_kWh
        """

        # Find start and end date
        date_start, date_end = self.data.index[0], self.data.index[-1]

        # Summarizing the columns
        results = {}
        for column in self.data.columns:
            results[column] = self.data[column].sum()


        # Adding filename to output string
        result = (
            f"""Data from: ...\\{self.file_name}\n"""
            f"""Start: {date_start.strftime("%Y-%m-%d")}\n"""
            f"""End:   {date_end.strftime("%Y-%m-%d")}\n"""
            f"""{'\n'.join([f'{key}: {value:.2f} kWh' for key, value in results.items()])}"""
        )

        return result

    
    @classmethod
    def from_excel(cls, file_path:str) -> ElOverblik:
        """
        Takes *.xlsx file from www.eloverblik.dk and load it into a ElOverblik object

        - Check file existense
        - Import file to DataFrame
        - Rename columns
        - Checking for critical columns
        - Adds UTC-column
        - Generates pivot-table
        - Sets UTC-column as index
        """

        # Check if file exist
        if not os.path.exists(file_path):
            raise FileNotFoundError(file_path)

        # Read file into Pandas DataFrame
        df = pd.read_excel(file_path)

        # Rename columns
        df = df.rename(mapper=header_rename_map, axis="columns")

        # Check for critical columns
        for column in ("From_date", "Volume", "Metering_point_type_Code"):
            if column not in df.columns:
                raise ValueError(f"Column {column} not found!")

        # Add 'UTC' column
        df["UTC"] = pd.to_datetime(df["From_date"]).dt.tz_localize(tz="Europe/Copenhagen", ambiguous="infer").dt.tz_convert("UTC")

        df = df.pivot_table(
            index="UTC",
            columns="Metering_point_type_Code",
            values="Volume",
            aggfunc="sum",
        )

        # Extracting file_name from file_path
        file_name = os.path.basename(file_path)

        return cls(df, file_name)


    @classmethod
    def from_csv(cls, file_path:str) -> ElOverblik:

        raise NotImplementedError
    

    def iter_days(self):
        """Iterate over entire dataframe and yields: date, subframe"""

        for date, group in self.data.groupby(by=self.data.index.date):
            yield date, group


    def iter_months(self):
        """Iterate over entire dataframe and yields: # month, subframe"""

        for date, group in self.data.groupby(by=self.data.index.month):
            yield date, group



if __name__ == "__main__":
    path = r"/home/schytz/Projects/Python/smart_power/data/Michael_2025-Nov_2026-Oct.xlsx"

    eo = ElOverblik.from_excel(path)

    for i, (date, group) in enumerate(eo.iter_days()):
        if i > 5:
            break

        else:
            print(date)
            print(group.head())