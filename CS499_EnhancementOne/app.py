"""
Grazioso Salvare Animal Shelter Dashboard

Application entry point for the Dash dashboard.
Connects to MongoDB, loads the initial animal data,
creates the dashboard layout, and registers callbacks.
"""

import pandas as pd
from dash import Dash

from CRUD_Python_Module import AnimalShelter
from layout import create_layout
from callbacks import register_callbacks


# --------------------------------------------------
# Database Connection
# --------------------------------------------------

# Initialize the custom CRUD module to establish a
# connection to the local MongoDB animal shelter database.
db = AnimalShelter()


# --------------------------------------------------
# Initial Data Loading
# --------------------------------------------------

# Retrieve all animal records from MongoDB to populate
# the dashboard when the application first starts.
df = pd.DataFrame.from_records(db.read({}))

# MongoDB automatically assigns an _id field to each document.
# Remove this field because ObjectId values cannot be directly
# serialized for display in the Dash DataTable.
# errors="ignore" prevents an exception if the column is missing.
df.drop(columns=["_id"], inplace=True, errors="ignore")


# --------------------------------------------------
# Dash Application Setup
# --------------------------------------------------

# Initialize the Dash application.
app = Dash(
    __name__,
    suppress_callback_exceptions=True
)

# Generate the dashboard layout using the initial dataset.
app.layout = create_layout(df)

# Register callbacks that handle filtering, statistics,
# chart updates, map interactions, and database errors.
register_callbacks(app, db)


# --------------------------------------------------
# Application Entry Point
# --------------------------------------------------

# Start the local Dash development server when this
# file is executed directly rather than imported.
if __name__ == "__main__":
    app.run(debug=True)
