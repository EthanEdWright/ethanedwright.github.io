"""
MongoDB CRUD Module for the Grazioso Salvare Dashboard.

Provides database connectivity and Create, Read, Update,
and Delete (CRUD) operations for animal shelter records
stored in the MongoDB 'aac' database.
"""

import os
from pymongo import MongoClient
from pymongo.errors import PyMongoError


class AnimalShelter:
    """
    Manage animal shelter records stored in MongoDB.

    Provides reusable CRUD methods for the 'animals'
    collection in the 'aac' database.
    """

    def __init__(self):
        """Initialize a configurable MongoDB connection."""

        mongo_uri = os.getenv(
            "MONGO_URI",
            "mongodb://localhost:27017"
        )

        database_name = os.getenv(
            "MONGO_DATABASE",
            "aac"
        )

        self.client = MongoClient(
            mongo_uri,
            serverSelectionTimeoutMS=5000
        )

        self.database = self.client[database_name]
        self.collection = self.database["animals"]

    def con_test(self):
        """
        Test the MongoDB connection.

        Returns:
            str: Connection status message.
        """

        try:
            # Ping the server to verify connectivity.
            self.client.admin.command("ping")
            return "Connection successful"

        except PyMongoError as error:
            return f"Connection failed: {error}"

    def create(self, data):
        """
        Insert multiple animal records into MongoDB.

        Args:
            data (list): Documents to insert.

        Returns:
            bool: True if successful, otherwise False.
        """

        if not data:
            return False

        try:
            self.collection.insert_many(data)
            return True

        except PyMongoError as error:
            print(f"Create error: {error}")
            return False

    def read(self, query):
        """
        Retrieve animal records matching a MongoDB query.

        Args:
            query (dict): MongoDB filter conditions.
                An empty dictionary retrieves all records.

        Returns:
            list: Matching animal documents.

        Raises:
            PyMongoError: If the database query fails.
        """

        # Treat None as an unfiltered query.
        if query is None:
            query = {}

        # Return matching documents as a list.
        # Allow database exceptions to propagate so the
        # dashboard can display an appropriate error.
        return list(self.collection.find(query))

    def aggregate_statistics(self, query):
        """
        Calculate animal statistics using a MongoDB
        aggregation pipeline.

        Args:
            query (dict): MongoDB filter conditions.

        Returns:
            dict: Animal summary, breed counts,
                and animal type counts.
        """

        if not isinstance(query, dict):
            raise TypeError("Query must be a dictionary.")

        pipeline = [
            # Filter records using the dashboard query.
            {"$match": query},

            # Calculate multiple statistics from the
            # same set of matching documents.
            {
                "$facet": {
                    "summary": [
                        {
                            "$set": {
                                "numeric_age": {
                                    "$convert": {
                                        "input": "$age_upon_outcome_in_weeks",
                                        "to": "double",
                                        "onError": None,
                                        "onNull": None
                                    }
                                }
                            }
                        },
                        {
                            "$group": {
                                "_id": None,
                                "total_animals": {"$sum": 1},
                                "average_age_weeks": {
                                    "$avg": {
                                        "$cond": [
                                            {
                                                "$and": [
                                                    {"$ne": ["$numeric_age", None]},
                                                    {"$gte": ["$numeric_age", 0]}
                                                ]
                                            },
                                            "$numeric_age",
                                            None
                                        ]
                                    }   
                                }
                            }
                        }
                    ],

                    "breed_counts": [
                        {
                            "$match": {
                                "breed": {
                                    "$type": "string",
                                    "$ne": ""
                                }
                            }
                        },
                        {
                            "$group": {
                                "_id": "$breed",
                                "count": {"$sum": 1}
                            }
                        },
                        {"$sort": {"count": -1, "_id": 1}}
                    ],

                    "animal_type_counts": [
                        {
                            "$match": {
                                "animal_type": {
                                    "$type": "string",
                                    "$ne": ""
                                }
                            }
                        },
                        {
                            "$group": {
                                "_id": "$animal_type",
                                "count": {"$sum": 1}
                            }
                        },
                        {"$sort": {"count": -1, "_id": 1}}
                    ]
                }
            }
        ]

        results = list(self.collection.aggregate(pipeline))

        return results[0] if results else {
            "summary": [],
            "breed_counts": [],
            "animal_type_counts": []
        }

    def update(self, query, new_values):
        """
        Update animal records matching a query.

        Args:
            query (dict): Conditions identifying records.
            new_values (dict): Fields and values to update.

        Returns:
            int: Number of documents modified.
        """

        # Prevent updates without a query or new values.
        if not query or not new_values:
            return 0

        try:
            result = self.collection.update_many(
                query,
                {"$set": new_values}
            )

            return result.modified_count

        except PyMongoError as error:
            print(f"Update error: {error}")
            return 0

    def delete(self, query):
        """
        Delete animal records matching a query.

        Args:
            query (dict): Conditions identifying records.

        Returns:
            int: Number of documents deleted.
        """

        # Prevent accidental deletion of all records.
        if not query:
            return 0

        try:
            result = self.collection.delete_many(query)
            return result.deleted_count

        except PyMongoError as error:
            print(f"Delete error: {error}")
            return 0

    def close(self):
        """
        Close the MongoDB client connection when no
        longer needed.
        """

        self.client.close()
