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
