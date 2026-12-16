import pandas as pd

# Local imports
from .el_overblik import ElOverblik
from .energi_data_service import EnergiDataService



class Power2:
    def __init__(self, usage:ElOverblik, prices:EnergiDataService):
        # Check for critical columns in 'ElOverblik' and 'EnergiDataService'

        self.usage = usage
        self.prices = prices

        # Joins relevant
        # <From_date>, <Øre_kWh>, <E17_kWh>/<ConsumptionMeteringPoint_kWh>, <D06_kWh>/<DeliveredToGrid_kWh>

        # Merges price and usage data
        self.data = pd.merge(
            left=prices.data, 
            right=usage.data, 
            how="outer",
            left_index=True,
            right_index=True,
        )




if __name__ == "__main__":
    path_ElOverblik = r"/home/schytz/Projects/Python/smart_power/data/Michael_2025-Nov_2026-Oct.xlsx"
    usage = ElOverblik.from_excel(path_ElOverblik)

    path_EnergiDataService = r"/home/schytz/Projects/Python/smart_power/data/EnergyReport_2025-Nov_2026-Oct.xlsx"
    prices = EnergiDataService.from_excel(path_EnergiDataService)

    p2 = Power2(usage, prices)

    print(p2.data.head())