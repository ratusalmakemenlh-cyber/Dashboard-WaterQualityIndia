# ============================================================
# DATA CLEANING & EDA SCRIPT
# Dataset: IndiaAffectedWaterQualityAreas.csv
# Output: compressed CSV full dataset, Excel sample + summaries, summary CSVs, cleaning_report.json
# ============================================================

from __future__ import annotations

import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / "data"
DATA_DIR.mkdir(exist_ok=True)

RAW_ZIP = BASE / "archive.zip"
RAW_CSV_CANDIDATES = [
    BASE / "IndiaAffectedWaterQualityAreas.csv",
    DATA_DIR / "IndiaAffectedWaterQualityAreas.csv",
]

if RAW_ZIP.exists():
    with ZipFile(RAW_ZIP) as zf:
        zf.extractall(BASE)

raw_csv = next((p for p in RAW_CSV_CANDIDATES if p.exists()), BASE / "IndiaAffectedWaterQualityAreas.csv")
if not raw_csv.exists():
    raise FileNotFoundError("File IndiaAffectedWaterQualityAreas.csv atau archive.zip belum ditemukan.")

raw = pd.read_csv(raw_csv, encoding="latin1")
original_rows = len(raw)
missing_before = raw.isna().sum().to_dict()

column_map = {
    "State Name": "state_name",
    "District Name": "district_name_raw",
    "Block Name": "block_name",
    "Panchayat Name": "panchayat_name",
    "Village Name": "village_name",
    "Habitation Name": "habitation_name",
    "Quality Parameter": "quality_parameter",
    "Year": "year_raw",
}
df = raw.rename(columns=column_map).copy()

for col in column_map.values():
    df[col] = (
        df[col].astype(str)
        .str.replace("\u00a0", " ", regex=False)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )

df = df.drop_duplicates().reset_index(drop=True)

df["district_code"] = df["district_name_raw"].str.extract(r"\(([^()]+)\)\s*$", expand=False).fillna("")
df["district_name"] = df["district_name_raw"].str.replace(r"\s*\([^()]+\)\s*$", "", regex=True).str.strip()

df["date"] = pd.to_datetime(df["year_raw"], dayfirst=True, errors="coerce")
df["year"] = df["date"].dt.year.astype("Int64")
df["month"] = df["date"].dt.month.astype("Int64")
df["month_name"] = df["date"].dt.strftime("%B")

for col in ["state_name", "district_name", "block_name", "panchayat_name", "village_name", "habitation_name"]:
    df[col] = df[col].str.title()
df["quality_parameter"] = df["quality_parameter"].str.title()

quality_order = sorted(df["quality_parameter"].dropna().unique().tolist())
quality_code_map = {name: idx for idx, name in enumerate(quality_order)}
df["quality_code"] = df["quality_parameter"].map(quality_code_map).astype("Int64")
df["record_count"] = 1
df["state_district"] = df["state_name"] + " | " + df["district_name"]
df["location_key"] = (
    df["state_name"] + " > " + df["district_name"] + " > " + df["block_name"] + " > "
    + df["panchayat_name"] + " > " + df["village_name"] + " > " + df["habitation_name"]
)
df["date_parse_status"] = np.where(df["date"].isna(), "Date parsing failed", "Valid date")

output_cols = [
    "state_name", "district_name", "district_code", "block_name", "panchayat_name",
    "village_name", "habitation_name", "quality_parameter", "quality_code",
    "date", "year", "month", "month_name", "record_count", "state_district",
    "location_key", "date_parse_status", "district_name_raw", "year_raw",
]
clean_df = df[output_cols].copy()
clean_df["date"] = clean_df["date"].dt.strftime("%Y-%m-%d")

# Full cleaned dataset saved as compressed CSV for dashboard and deployment friendliness.
clean_csv = DATA_DIR / "water_quality_cleaned.csv"
clean_df.to_csv(clean_csv, index=False, encoding="utf-8-sig")
zip_path = DATA_DIR / "water_quality_cleaned_csv.zip"
with ZipFile(zip_path, "w", compression=ZIP_DEFLATED, compresslevel=9) as zf:
    zf.write(clean_csv, arcname="water_quality_cleaned.csv")
clean_csv.unlink()

# Summary CSVs, calculated from full cleaned data.
quality_summary = clean_df.groupby("quality_parameter", as_index=False).agg(
    total_records=("record_count", "sum"), states=("state_name", "nunique"), districts=("district_name", "nunique"), habitations=("habitation_name", "nunique")
).sort_values("total_records", ascending=False)
state_parameter = clean_df.groupby(["state_name", "quality_parameter"], as_index=False)["record_count"].sum().sort_values(["state_name", "record_count"], ascending=[True, False])
year_parameter = clean_df.groupby(["year", "quality_parameter"], as_index=False)["record_count"].sum().sort_values(["year", "quality_parameter"])
state_summary = clean_df.groupby("state_name", as_index=False).agg(
    total_records=("record_count", "sum"), districts=("district_name", "nunique"), blocks=("block_name", "nunique"), villages=("village_name", "nunique"), habitations=("habitation_name", "nunique"), parameters=("quality_parameter", "nunique")
)
dom = state_parameter.sort_values(["state_name", "record_count"], ascending=[True, False]).drop_duplicates("state_name")
state_summary = state_summary.merge(dom[["state_name", "quality_parameter", "record_count"]].rename(columns={"quality_parameter": "dominant_parameter", "record_count": "dominant_parameter_records"}), on="state_name", how="left")
district_parameter = clean_df.groupby(["state_name", "district_name", "quality_parameter"], as_index=False)["record_count"].sum().sort_values("record_count", ascending=False)

quality_summary.to_csv(DATA_DIR / "quality_summary.csv", index=False, encoding="utf-8-sig")
state_summary.to_csv(DATA_DIR / "state_summary.csv", index=False, encoding="utf-8-sig")
state_parameter.to_csv(DATA_DIR / "state_parameter_summary.csv", index=False, encoding="utf-8-sig")
year_parameter.to_csv(DATA_DIR / "year_parameter_summary.csv", index=False, encoding="utf-8-sig")
district_parameter.to_csv(DATA_DIR / "district_parameter_summary.csv", index=False, encoding="utf-8-sig")

# Excel: sample 50,000 row-level records + full summaries.
excel_path = DATA_DIR / "water_quality_cleaned_sample_summary.xlsx"
core_cols = [
    "state_name", "district_name", "district_code", "block_name", "panchayat_name",
    "village_name", "habitation_name", "quality_parameter", "quality_code",
    "date", "year", "month", "month_name", "record_count",
]
sample = clean_df[core_cols].head(50000)
with pd.ExcelWriter(excel_path, engine="xlsxwriter") as writer:
    sample.to_excel(writer, sheet_name="Cleaned_Data_Sample", index=False)
    quality_summary.to_excel(writer, sheet_name="Quality_Summary", index=False)
    state_summary.to_excel(writer, sheet_name="State_Summary", index=False)
    state_parameter.to_excel(writer, sheet_name="State_Parameter", index=False)
    year_parameter.to_excel(writer, sheet_name="Year_Parameter", index=False)
    district_parameter.to_excel(writer, sheet_name="District_Parameter", index=False)
    workbook = writer.book
    header_format = workbook.add_format({"bold": True, "font_color": "white", "bg_color": "#70C1B3", "align": "center", "valign": "vcenter", "text_wrap": True})
    note_format = workbook.add_format({"text_wrap": True, "valign": "top"})
    title_format = workbook.add_format({"bold": True, "font_color": "white", "bg_color": "#247BA0", "align": "center", "font_size": 14})
    for sheet_name, df_sheet in {
        "Cleaned_Data_Sample": sample,
        "Quality_Summary": quality_summary,
        "State_Summary": state_summary,
        "State_Parameter": state_parameter,
        "Year_Parameter": year_parameter,
        "District_Parameter": district_parameter,
    }.items():
        ws = writer.sheets[sheet_name]
        ws.freeze_panes(1, 0)
        for col_num, value in enumerate(df_sheet.columns.values):
            ws.write(0, col_num, value, header_format)
            ws.set_column(col_num, col_num, 18 if value not in ["habitation_name", "panchayat_name", "village_name"] else 25)
    readme = workbook.add_worksheet("README")
    readme.merge_range("A1:D1", "Water Quality Cleaned Dataset - Excel Sample & Full Summary", title_format)
    rows = [
        ["Item", "Description"],
        ["Full dataset used by dashboard", "data/water_quality_cleaned_csv.zip, containing the full cleaned records."],
        ["Excel row-level sheet", "Cleaned_Data_Sample contains first 50,000 cleaned records for easier review in Excel."],
        ["Summary sheets", "Calculated from the full cleaned dataset, not only the sample."],
        ["Interpretation", "Records represent affected locations/areas by quality parameter, not laboratory concentration values."],
    ]
    for r, row in enumerate(rows, start=1):
        for c, val in enumerate(row):
            readme.write(r, c, val, header_format if r == 1 else note_format)
    readme.set_column("A:A", 30)
    readme.set_column("B:D", 70)

report = {
    "source_file": raw_csv.name,
    "encoding_used": "latin1",
    "original_rows": int(original_rows),
    "cleaned_rows": int(len(clean_df)),
    "removed_exact_duplicate_rows": int(original_rows - len(clean_df)),
    "missing_values_before_cleaning": {k: int(v) for k, v in missing_before.items()},
    "missing_values_after_cleaning": {k: int(v) for k, v in clean_df.isna().sum().to_dict().items()},
    "year_range": [int(clean_df["year"].min()), int(clean_df["year"].max())],
    "quality_code_map": quality_code_map,
}
(DATA_DIR / "cleaning_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

print("Selesai cleaning")
print(json.dumps(report, indent=2))
