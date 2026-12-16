import pandas as pd
import os


class EnergiDataService:
    def __init__(self, energi_data_service:pd.DataFrame, file_path:str):
        self.data = energi_data_service
        self.file_path = file_path


    def __str__(self) -> str:
        date_start, date_end = self.data["TimeDK"].iloc[0], self.data["TimeDK"].iloc[-1]

        return (
            f"""{'File name:':13}{os.path.basename(self.file_path)}\n"""
            f"""{'From:':13}{date_start}\n"""
            f"""{'To:':13}{date_end}"""
        )


    @classmethod
    def from_csv(cls, file_path:str):
        """Imports Energi Data Service data from *.csv file"""

        raise NotImplementedError


    @classmethod
    def from_excel(cls, file_path:str):
        """Imports Energi Data Service data from *.excel file"""

        # Columns are <TimeUTC>, <TimeDK>, <DK1_DKK/MWh>
        df = pd.read_excel(file_path)

        # Check for critical columns
        critical_columns = ["TimeUTC", "DK1_DKK/MWh"]
        if any([cc not in df.columns for cc in critical_columns]):
            raise ValueError(f"Missing column: {' or '.join(critical_columns)}")

        # Converting <str>time to <datetime>time
        df["UTC"] = pd.to_datetime(df["TimeUTC"], utc=True)

        # Drop redundant columns
        df = df.drop(columns=["TimeDK", "TimeUTC"])

        # Setting UTC as index
        df = df.set_index("UTC")

        return cls(df, file_path)


    def get_sampling_rate(self) -> float:
        """Returns the sampeling rate of the dataset"""
        diff = self.data["UTC"].diff()

        # Calculate mean and median
        diff_mean, diff_median = diff.mean(), diff.median()

        # Checking for discontinuity
        if diff_mean != diff_median:
            raise ValueError("Sampling rate is discontinuous!")

        return diff_mean
    

    def quarter2hour(self) -> pd.DataFrame:
        """Averages the quarterly records into hourly records"""

        return self.data.set_index('UTC').resample('1h').mean()
    
    

if __name__ == "__main__":
    file_path = r"/home/schytz/Projects/Python/smart_power/data/EnergyReport_2025-Nov_2026-Oct.xlsx"

    eds = EnergiDataService.from_excel(file_path)

    print(eds.data.info())
    print(eds.data.head())
