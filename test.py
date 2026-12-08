from . import tools


def test_eloverblikTool():
    paths = [
        r"data/Consumption and production.xlsx",
        r"data/Michael_2025-Nov_2026-Oct.xlsx",
        r"data/Michael_2025.xlsx",
    ]

    for path in paths:
        df = tools.import_excel(path)
        print(path)
        print(df.info())
        print("\n")

    return None


def test_ElOverblik():
    path = r"data/Consumption and production.xlsx"


if __name__ == "__main__":

    test_eloverblikTool()
