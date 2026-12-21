"""
Database Setup Module

Configures indexes, schema validation, and data
integrity constraints for the Grazioso Salvare
Animal Shelter Dashboard.
"""

import csv
import math

from pathlib import Path
from pymongo import ASCENDING, UpdateOne
from CRUD_Python_Module import AnimalShelter
from pymongo import ASCENDING
from CRUD_Python_Module import AnimalShelter

CSV_PATH = (
    Path(__file__).resolve().parent
    / "original"
    / "aac_shelter_outcomes.csv"
)

# Define required fields and acceptable data types.
ANIMAL_SCHEMA = {
    "bsonType": "object",

    "required": [
        "animal_id",
        "animal_type",
        "breed",
        "age_upon_outcome_in_weeks",
        "datetime"
    ],

    "properties": {
        "animal_id": {
            "bsonType": "string",
            "minLength": 1
        },
        "animal_type": {
            "bsonType": "string",
            "minLength": 1
        },
        "breed": {
            "bsonType": "string",
            "minLength": 1
        },
        "age_upon_outcome_in_weeks": {
            "bsonType": [
                "int", "double", "long", "decimal", "null"
            ],
            "minimum": 0
        },
        "datetime": {
            "bsonType": "string",
            "pattern": r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$"
        }
    }
}


def clean_invalid_ages(collection):
    """
    Replace the known invalid historical age with null.

    Preserve the animal record without inventing an age.
    """

    result = collection.update_one(
        {
            "animal_id": "A749253",
            "datetime": "2017-05-12 16:43:00",
            "age_upon_outcome_in_weeks": {"$lt": 0}
        },
        {
            "$set": {
                "age_upon_outcome_in_weeks": None
            }
        }
    )

    print(f"Invalid ages corrected: {result.modified_count}")


def configure_validation(collection):
    """
    Verify existing records and enable MongoDB
    schema validation.
    """

    invalid_count = collection.count_documents({
        "$nor": [
            {"$jsonSchema": ANIMAL_SCHEMA}
        ]
    })

    if invalid_count > 0:
        raise ValueError(
            f"{invalid_count} records violate the schema."
        )

    collection.database.command(
        "collMod",
        collection.name,
        validator={"$jsonSchema": ANIMAL_SCHEMA},
        validationLevel="strict",
        validationAction="error"
    )

    print("Schema validation enabled.")


def create_indexes(collection):
    """
    Create indexes for query performance and
    duplicate outcome prevention.
    """

    rescue_index = collection.create_index(
        [
            ("animal_type", ASCENDING),
            ("sex_upon_outcome", ASCENDING),
            ("age_upon_outcome_in_weeks", ASCENDING)
        ],
        name="rescue_filter_idx"
    )

    print(f"Index ready: {rescue_index}")

    unique_index = collection.create_index(
        [
            ("animal_id", ASCENDING),
            ("datetime", ASCENDING)
        ],
        name="unique_animal_outcome_idx",
        unique=True
    )

    print(f"Index ready: {unique_index}")

def ensure_collection(database):
    """Create the animals collection if it does not exist."""

    if "animals" not in database.list_collection_names():
        database.create_collection("animals")
        print("Animals collection created.")


def import_dataset(collection):
    """
    Import the original animal shelter CSV dataset.

    Convert numeric values, handle missing data,
    and prevent duplicate imports.
    """

    numeric_fields = {
        "age_upon_outcome_in_weeks",
        "location_lat",
        "location_long"
    }

    operations = []
    seen_keys = set()

    with CSV_PATH.open(
        mode="r",
        encoding="utf-8-sig",
        newline=""
    ) as csv_file:

        reader = csv.DictReader(csv_file)

        for row in reader:

            record = {}

            for field, value in row.items():

                # Ignore the CSV's unnamed row index.
                if not field or field == "Unnamed: 0":
                    continue

                # Represent missing values using None.
                if value is None or not value.strip():
                    record[field] = None

                # Convert numeric fields from CSV strings.
                elif field in numeric_fields:
                    number = float(value)

                    record[field] = (
                        number if math.isfinite(number)
                        else None
                    )

                else:
                    record[field] = value

            # Treat invalid negative ages as unknown.
            age = record.get("age_upon_outcome_in_weeks")

            if age is not None and age < 0:
                record["age_upon_outcome_in_weeks"] = None

            # Identify each unique animal outcome.
            outcome_key = (
                record["animal_id"],
                record["datetime"]
            )

            # Detect duplicate outcomes within the CSV.
            if outcome_key in seen_keys:
                raise ValueError(
                    f"Duplicate CSV outcome: {outcome_key}"
                )

            seen_keys.add(outcome_key)

            # Insert the record only if it doesn't exist.
            operations.append(
                UpdateOne(
                    {
                        "animal_id": record["animal_id"],
                        "datetime": record["datetime"]
                    },
                    {
                        "$setOnInsert": record
                    },
                    upsert=True
                )
            )

    if not operations:
        raise ValueError("The CSV dataset is empty.")

    result = collection.bulk_write(operations)

    print(f"Records imported: {result.upserted_count}")
    print(f"Existing records: {result.matched_count}")

def main():
    """Initialize and configure the database."""

    db = AnimalShelter()

    try:
        db.client.admin.command("ping")

        print("Connected to MongoDB.")
        print(f"Database: {db.database.name}")

        ensure_collection(db.database)
        clean_invalid_ages(db.collection)
        configure_validation(db.collection)
        create_indexes(db.collection)
        import_dataset(db.collection)

        print(
            f"Total records: "
            f"{db.collection.count_documents({})}"
        )

        print("Database setup completed successfully.")

    finally:
        db.close()


if __name__ == "__main__":
    main()