"""
CSV Cleaner
-----------
Cleans a messy CSV file and saves a tidy copy, plus a short report
of everything that was changed.

Usage:
    python csv_cleaner.py input.csv
    python csv_cleaner.py input.csv -o cleaned.csv
    python csv_cleaner.py input.csv --fill-numeric median
"""

import argparse
import re
import sys
from pathlib import Path

import pandas as pd


def clean_column_name(name: str) -> str:
    """'  Full Name ' -> 'full_name'"""
    name = str(name).strip().lower()
    name = re.sub(r"[^a-z0-9]+", "_", name)
    return name.strip("_")


def clean_text(value):
    """Trim spaces, collapse repeated spaces, apply Title Case."""
    if pd.isna(value):
        return value
    value = re.sub(r"\s+", " ", str(value)).strip()
    return value.title() if value else pd.NA


def clean_email(value):
    """Lowercase and trim emails; invalid ones become empty."""
    if pd.isna(value):
        return value
    value = str(value).strip().lower()
    return value if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value) else pd.NA


def clean_phone(value):
    """Keep digits and a leading +; drop everything else."""
    if pd.isna(value):
        return value
    value = str(value).strip()
    plus = "+" if value.startswith("+") else ""
    digits = re.sub(r"\D", "", value)
    return plus + digits if digits else pd.NA


def clean_dataframe(df: pd.DataFrame, fill_numeric: str = "none"):
    """Return (cleaned_df, report_dict)."""
    report = {"rows_before": len(df), "cols_before": len(df.columns)}

    # 1. Tidy column names
    df.columns = [clean_column_name(c) for c in df.columns]

    # 2. Remove rows that are completely empty
    df = df.replace(r"^\s*$", pd.NA, regex=True)
    before = len(df)
    df = df.dropna(how="all")
    report["empty_rows_removed"] = before - len(df)

    # 3. Clean each column based on its name / type
    for col in df.columns:
        if "email" in col:
            df[col] = df[col].map(clean_email)
        elif "phone" in col or "mobile" in col:
            df[col] = df[col].map(clean_phone)
        elif "date" in col:
            df[col] = pd.to_datetime(df[col], errors="coerce", format="mixed").dt.strftime("%Y-%m-%d")
        elif df[col].dtype == object or str(df[col].dtype).startswith("str"):
            numeric = pd.to_numeric(df[col].astype(str).str.replace(r"[,\s$]", "", regex=True), errors="coerce")
            # Treat as a number column if most values convert cleanly
            if numeric.notna().sum() >= 0.8 * df[col].notna().sum() and df[col].notna().sum() > 0:
                df[col] = numeric
            else:
                df[col] = df[col].map(clean_text)

    # 4. Remove duplicate rows
    before = len(df)
    df = df.drop_duplicates()
    report["duplicates_removed"] = before - len(df)

    # 5. Optionally fill missing numbers
    report["missing_filled"] = 0
    if fill_numeric in ("mean", "median"):
        for col in df.select_dtypes(include="number").columns:
            missing = int(df[col].isna().sum())
            if missing:
                fill = df[col].mean() if fill_numeric == "mean" else df[col].median()
                known = df[col].dropna()
                whole = (known == known.round()).all()
                df[col] = df[col].fillna(round(fill) if whole else round(fill, 2))
                report["missing_filled"] += missing

    # 6. Show whole numbers as 25 instead of 25.0
    for col in df.select_dtypes(include="number").columns:
        values = df[col].dropna()
        if len(values) and (values == values.round()).all():
            df[col] = df[col].astype("Int64")

    report["rows_after"] = len(df)
    report["missing_left"] = int(df.isna().sum().sum())
    return df.reset_index(drop=True), report


def print_report(report: dict, output_path: Path):
    print("\n=== CLEANING REPORT ===")
    print(f"Rows before          : {report['rows_before']}")
    print(f"Empty rows removed   : {report['empty_rows_removed']}")
    print(f"Duplicates removed   : {report['duplicates_removed']}")
    print(f"Missing numbers filled: {report['missing_filled']}")
    print(f"Rows after           : {report['rows_after']}")
    print(f"Missing cells left   : {report['missing_left']}")
    print(f"Saved to             : {output_path}\n")


def main():
    parser = argparse.ArgumentParser(description="Clean a messy CSV file.")
    parser.add_argument("input", help="Path to the messy CSV file")
    parser.add_argument("-o", "--output", help="Where to save the cleaned CSV")
    parser.add_argument(
        "--fill-numeric",
        choices=["none", "mean", "median"],
        default="none",
        help="Fill missing numeric values (default: leave empty)",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        sys.exit(f"File not found: {input_path}")

    output_path = Path(args.output) if args.output else input_path.with_name(input_path.stem + "_cleaned.csv")

    df = pd.read_csv(input_path, dtype=str, skip_blank_lines=False)
    cleaned, report = clean_dataframe(df, fill_numeric=args.fill_numeric)
    cleaned.to_csv(output_path, index=False)
    print_report(report, output_path)


if __name__ == "__main__":
    main()
