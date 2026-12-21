"""
Database Initialization

Imports the animal shelter dataset into MongoDB
for the Grazioso Salvare dashboard.
"""

import csv
from pathlib import Path
from CRUD_Python_Module import AnimalShelter


CSV_PATH = Path(__file__).resolve().parent / "aac_shelter_outcomes.csv"


def main():
    db = AnimalShelter()

    try:
        db.client.admin.command("ping")
        print("Connected to MongoDB.")

        # Preserve existing database records.
        existing_count = db.collection.count_documents({})

        if existing_count > 0:
            print(f"Database already contains {existing_count} records.")
            print("Import skipped.")
            return

        records = []

        numeric_fields = {
            "location_lat",
            "location_long",
            "age_upon_outcome_in_weeks"
        }

        with CSV_PATH.open(
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:
                record = {}

                for field, value in row.items():

                    if not field or field == "Unnamed: 0":
                        continue

                    if value is None or not value.strip():
                        record[field] = None

                    elif field in numeric_fields:
                        record[field] = float(value)

                    else:
                        record[field] = value

                records.append(record)

        if not records:
            raise ValueError("The dataset is empty.")

        db.collection.insert_many(records)

        print(f"Successfully imported {len(records)} records.")

    finally:
        db.close()


if __name__ == "__main__":
    main()