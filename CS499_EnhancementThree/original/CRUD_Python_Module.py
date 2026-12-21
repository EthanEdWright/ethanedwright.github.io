from pymongo import MongoClient

class AnimalShelter:
    """
    AnimalShelter class provides basic CRUD operations
    for the 'animals' collection in the 'aac' MongoDB database.
    """

    def __init__(self, user, password):
        HOST = "localhost"
        PORT = 27017
        DB = "aac"
        COL = "animals"

        self.client = MongoClient(f"mongodb://{user}:{password}@{HOST}:{PORT}")
        self.database = self.client[DB]
        self.collection = self.database[COL]
        
    def con_test(self):
        """
        Test MongoDB connection
        """
        try:
            self.client.admin.command('ping')
            return "Connection successful"
        except Exception as e:
            return f"Connection failed: {e}"

    def create(self, data):
        """
        Insert document into collection
        Return True if successful, False otherwise
        """
        try:
            if data:
                self.collection.insert_many(data)
                return True
            else:
                return False
        except Exception as e:
            print(f"Create error: {e}")
            return False

    def read(self, query):
        """
        Read documents using find()
        Return list of results or empty list
        """
        try:
            if query is None:
                return list(self.collection.find({}))
            else:
                return list(self.collection.find(query))
        except Exception as e:
            print(f"Read error: {e}")
            return []

    def update(self, query, new_values):
        """
        Update document(s)
        Return number of modified documents
        """
        try:
            if query and new_values:
                result = self.collection.update_many(query, {"$set": new_values})
                return result.modified_count
            else:
                return 0
        except Exception as e:
            print(f"Update error: {e}")
            return 0

    def delete(self, query):
        """
        Delete document(s)
        Return number of deleted documents
        """
        try:
            if query:
                result = self.collection.delete_many(query)
                return result.deleted_count
            else:
                return 0
        except Exception as e:
            print(f"Delete error: {e}")
            return 0
        
        