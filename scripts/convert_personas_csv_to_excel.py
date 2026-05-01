from pathlib import Path

import pandas as pd


SOURCE_PATH = Path("data/Personas + Provisioning.csv")
OUTPUT_PATH = Path("data/excels/Personas + Provisioning.xlsx")
SHEET_NAME = "Personas + Provisioning"


def main() -> None:
    dataframe = pd.read_csv(SOURCE_PATH)
    with pd.ExcelWriter(OUTPUT_PATH, engine="openpyxl") as writer:
        dataframe.to_excel(writer, index=False, sheet_name=SHEET_NAME)


if __name__ == "__main__":
    main()
