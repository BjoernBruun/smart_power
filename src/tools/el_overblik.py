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


def rename_column(eloverblik:pd.DataFrame) -> pd.DataFrame:
    """Changes the column name to the english ones for uniformity"""

    return eloverblik.rename(mapper=header_rename_map, axis="columns")


def import_excel(file_path:str) -> pd.DataFrame:
    # Check if file exist
    if not os.path.exists(file_path):
        raise FileNotFoundError(file_path)
    
    # Read file into Pandas DataFrame
    df = pd.read_excel(file_path)
    
    # Rename columns
    df = rename_column(df)


    return df


class ElOverblik:
    def __init__(self, el_overblik:pd.DataFrame, file_name:str):
        self.df = el_overblik
        self.file_name = file_name


    def __str__(self):
        """
        Summary of the loaded file
        
        - MeasuringPointID 
        - From_date
        - To_date
        - Volume
        - MeasuringUnit
        - MeteringPointType
        - MeteringPointTypeCode

        """

        resume_series = []
        for name, g in self.df.groupby(by="MeteringPointTypeCode"):

            # Manipulating row
            row_one = g.iloc[0]
            row_one["To_date"] = g.To_date.iloc[-1]
            row_one["Volume"] = g.Volume.sum()

            resume_series.append(row_one)

        # Concating resume_series into resume_dataframe
        resume_dataframe = pd.concat(resume_series, axis=1, ignore_index=True).transpose()

        # Adding filename to output string
        result = f"Data from: ...\\{self.file_name}\n\n{resume_dataframe.to_string()}"
        
        return result

    
    @classmethod
    def from_excel(cls, file_path:str) -> ElOverblik:

        # Check if file exist
        if not os.path.exists(file_path):
            raise FileNotFoundError(file_path)

        # Read file into Pandas DataFrame
        df = pd.read_excel(file_path)

        # Rename columns
        df = rename_column(df)

        # Check for critical columns
        critical_columns = [
            "Metering_point_ID", 
            "From_date", 
            "Volume", 
            "Metering_point_type_Code", 
            "Metering_point_type",
        ]
        if any([cc not in df.columns for cc in critical_columns]):
            raise ValueError(f"Column name; {' or '.join(df.columns)} not found!")

        df["utc"] = pd.to_datetime(df["From_date"]).dt.tz_localize("Europe/Copenhagen").dt.tz_convert("UTC")

        # Extracting file_name from file_path
        file_name = os.path.basename(file_path)

        return cls(import_excel(file_path), file_name)


    @classmethod
    def from_csv(cls, file_path:str) -> ElOverblik:

        raise NotImplementedError


    def flatten(self) -> pd.DataFrame:
            """Flattens the data along <Metering_point_type_Code>"""
    
            # Flattening DataFrame
            subframes = []
            for name, group in self.df.groupby(by="Metering_point_type_Code"):
                subframe = group[["utc", "Volume"]]
                subframes.append(subframe.rename({"Volume": str(name)+"_kWh"}, axis="columns"))
    
            # Merging subframes
            df = subframes[0]
            for subframe in subframes[1:]:
                df = pd.merge(left=df, right=subframe, how="outer", on="utc")
    
            return df
    

    def get_MeteringPointType(self) -> None:
        """Prints available Metering Point Type Code"""

        for mpt, mptc in zip(self.df["Metering_point_type"].unique(), self.df["Metering_point_type_Code"].unique()):
            print(f"{mptc}{':':3} {mpt}")


        return None
    

    def iter_days(self):
        """Iterate over entire dataframe and yields subframes of days"""

        for date, group in self.df.groupby(by=self.df["From_date"].dt.date):
            yield date, group


    def iter_months(self):
        """Iterate over entire dataframe and yields subframes of month"""

        for date, group in self.df.groupby(by=self.df["From_date"].dt.month):
            yield date, group