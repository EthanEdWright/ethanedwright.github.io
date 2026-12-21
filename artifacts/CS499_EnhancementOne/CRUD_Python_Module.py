"""
MongoDB CRUD Module for the Grazioso Salvare Dashboard.

Provides database connectivity and Create, Read, Update,
and Delete (CRUD) operations for animal shelter records
stored in the MongoDB 'aac' database.
"""

from pymongo import MongoClient
from pymongo.errors import PyMongoError


class AnimalShelter:
    """
    Manage animal shelter records stored in MongoDB.

    Provides reusable CRUD methods for the 'animals'
    collection in the 'aac' database.
    """

    # Local MongoDB connection configuration.
    HOST = "localhost"
    PORT = 27017
    DATABASE = "aac"
    COLLECTION = "animals"

    def __init__(self):
        """
        Initialize the MongoDB client and select the
        database and collection used by the dashboard.
        """

        # Connect to the local MongoDB server.
        self.client = MongoClient(
            host=self.HOST,
            port=self.PORT,
            serverSelectionTimeoutMS=5000
        )

        # Select the database and animal collection.
        self.database = self.client[self.DATABASE]
        self.collection = self.database[self.COLLECTION]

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
