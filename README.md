# CSV Cleaner

A simple Python tool that takes a messy CSV file and gives you a clean, ready-to-use copy, plus a short report of what was fixed.

## What it fixes

- Messy column names (`" Full Name "` becomes `full_name`)
- Completely empty rows
- Duplicate rows
- Extra spaces and inconsistent capitalization in names
- Invalid or badly formatted email addresses
- Phone numbers with dashes, brackets and spaces
- Dates written in different formats (all become `YYYY-MM-DD`)
- Numbers written as `"$62,500"` or `"50,000"`
- Missing numbers (optional: fill with the mean or median)

## Requirements

- Python 3.9+
- pandas (`pip install pandas`)

## How to use

```bash
python csv_cleaner.py sample_messy.csv
python csv_cleaner.py sample_messy.csv -o cleaned.csv
python csv_cleaner.py sample_messy.csv --fill-numeric median
```

## Example

Before (`sample_messy.csv`):

```
 Full Name ,Email Address,Phone Number,Signup Date,Age,Salary
  ali   khan ,ALI.KHAN@Gmail.com,0300-1234567,2024/01/15,25,"50,000"
sara AHMED,sara@@mail,+92 321 7654321,15-02-2024,,"$62,500"
,,,,,
```

After (`sample_cleaned.csv`):

```
full_name,email_address,phone_number,signup_date,age,salary
Ali Khan,ali.khan@gmail.com,03001234567,2024-01-15,25,50000
Sara Ahmed,,+923217654321,2024-02-15,30,62500
```

## Author

Hifza Nisar
