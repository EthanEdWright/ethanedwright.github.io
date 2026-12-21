"""
Database Integration Tests

Verify the functionality, performance, and data
integrity of the animal shelter MongoDB database.
"""

import os
import unittest

from uuid import uuid4
from pymongo.errors import DuplicateKeyError, WriteError

from CRUD_Python_Module import AnimalShelter
from database_setup import ANIMAL_SCHEMA, import_dataset
from filters import build_rescue_query


class TestDatabase(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Connect to the isolated test database."""

        if os.getenv("MONGO_DATABASE") != "aac_enhancement_test":
            raise RuntimeError(
                "Database tests must use aac_enhancement_test."
            )

        cls.db = AnimalShelter()
        cls.addClassCleanup(cls.db.close)

        cls.db.client.admin.command("ping")
        cls.collection = cls.db.collection

    def setUp(self):
        """Generate a unique identifier for test records."""

        self.test_id = f"TEST_{uuid4().hex}"

        # Remove only records created by this test.
        self.addCleanup(
            self.collection.delete_many,
            {"animal_id": self.test_id}
        )

    def sample_record(self):
        """Return a valid sample animal outcome."""

        return {
            "animal_id": self.test_id,
            "animal_type": "Dog",
            "breed": "Labrador Retriever",
            "datetime": "2026-01-01 12:00:00",
            "age_upon_outcome_in_weeks": 52
        }

    def test_dataset_count(self):
        """Verify that all original records are present."""

        self.assertEqual(
            self.collection.count_documents({}),
            10000
        )

    def test_schema_compliance(self):
        """Verify that existing records satisfy the schema."""

        invalid_count = self.collection.count_documents({
            "$nor": [
                {"$jsonSchema": ANIMAL_SCHEMA}
            ]
        })

        self.assertEqual(invalid_count, 0)

    def test_water_rescue_aggregation(self):
        """Verify the Water Rescue aggregation results."""

        query = build_rescue_query("WATER")
        results = self.db.aggregate_statistics(query)

        summary = results["summary"][0]

        self.assertEqual(summary["total_animals"], 25)

        self.assertAlmostEqual(
            summary["average_age_weeks"],
            59.81260714285716,
            places=6
        )

        self.assertEqual(
            results["animal_type_counts"],
            [{"_id": "Dog", "count": 25}]
        )

        self.assertEqual(
            results["breed_counts"][0]["_id"],
            "Labrador Retriever Mix"
        )

        self.assertEqual(
            results["breed_counts"][0]["count"],
            17
        )

    def test_invalid_age_rejected(self):
        """Verify that negative ages are rejected."""

        record = self.sample_record()
        record["age_upon_outcome_in_weeks"] = -10

        with self.assertRaises(WriteError) as context:
            self.collection.insert_one(record)

        # MongoDB error code for document validation failure.
        self.assertEqual(context.exception.code, 121)

    def test_duplicate_outcome_rejected(self):
        """Verify that duplicate outcomes are rejected."""

        record = self.sample_record()

        self.collection.insert_one(record.copy())

        with self.assertRaises(DuplicateKeyError):
            self.collection.insert_one(record.copy())

    def test_multiple_outcomes_allowed(self):
        """Allow the same animal to have different outcomes."""

        first_record = self.sample_record()
        second_record = self.sample_record()

        second_record["datetime"] = "2026-02-01 12:00:00"

        self.collection.insert_one(first_record)
        self.collection.insert_one(second_record)

        count = self.collection.count_documents({
            "animal_id": self.test_id
        })

        self.assertEqual(count, 2)

    def test_query_performance(self):
        """Compare indexed and unindexed query execution."""

        query = build_rescue_query("WATER")

        # Force a collection scan for the baseline.
        baseline = self.db.database.command(
            "explain",
            {
                "find": self.collection.name,
                "filter": query,
                "hint": {"$natural": 1}
            },
            verbosity="executionStats"
        )

        # Allow MongoDB to select its execution plan.
        optimized = self.db.database.command(
            "explain",
            {
                "find": self.collection.name,
                "filter": query
            },
            verbosity="executionStats"
        )

        before = baseline["executionStats"]
        after = optimized["executionStats"]

        # Optimization must not change the result count.
        self.assertEqual(
            before["nReturned"],
            after["nReturned"]
        )

        # The index should reduce the documents examined.
        self.assertLess(
            after["totalDocsExamined"],
            before["totalDocsExamined"]
        )

        print("\nQuery Performance:")
        print(
            "Before:",
            before["totalDocsExamined"],
            "documents examined"
        )
        print(
            "After:",
            after["totalDocsExamined"],
            "documents examined"
        )

    def test_duplicate_import_prevention(self):
        """Verify that reimporting does not duplicate records."""

        before = self.collection.count_documents({})

        import_dataset(self.collection)

        after = self.collection.count_documents({})

        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main(verbosity=2)