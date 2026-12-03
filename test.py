from src import eloverblik_tool


def test_eloverblikTool():
    paths = [
        r"data/Consumption and production.xlsx",
        r"data/Michael_2025-Nov_2026-Oct.xlsx",
        r"data/Michael_2025.xlsx",
    ]

    for path in paths:
        df = eloverblik_tool.read_xlsx(path)
        print(path)
        print(df.info())
        print("\n")

    return None


if __name__ == "__main__":

    test_eloverblikTool()
