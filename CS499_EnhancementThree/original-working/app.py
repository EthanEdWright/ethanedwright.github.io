from dash import Dash
import dash_leaflet as dl
from dash import dcc, html
import plotly.express as px
from dash import dash_table
from dash.dependencies import Input, Output, State
import base64

# Configure OS routines
import os

# Configure the plotting routines
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# Import custom CRUD module (connects dashboard to MongoDB)
from CRUD_Python_Module import AnimalShelter  

###########################
# Data Manipulation / Model
###########################
# Hardcoded credentials
username = "aacuser"
password = "SuperSecretPassword1"

# Connect to database via CRUD Module
db = AnimalShelter(username, password)

# class read method must support return of list object and accept projection json input
# sending the read method an empty document requests all documents be returned
df = pd.DataFrame.from_records(db.read({}))

# MongoDB v5+ is going to return the '_id' column and that is going to have an 
# invlaid object type of 'ObjectID' - which will cause the data_table to crash - so we remove
# it in the dataframe here. The df.drop command allows us to drop the column. If we do not set
# inplace=True - it will reeturn a new dataframe that does not contain the dropped column(s)
df.drop(columns=['_id'],inplace=True)

## Debug
# print(len(df.to_dict(orient='records')))
# print(df.columns)


#########################
# Dashboard Layout / View
#########################
app = Dash(__name__)

# Load Grazioso Salvare logo image and encode for web display
image_filename = 'Grazioso Salvare Logo.png'
encoded_image = base64.b64encode(open(image_filename, 'rb').read())

app.layout = html.Div([
    # Header section with clickable logo (links to SNHU) and unique identifier
    html.Center([
        html.A(
            html.Img(
                src='data:image/png;base64,{}'.format(encoded_image.decode()),
                style={'height': '200px'}  # Controls logo size
            ),
            href='https://www.snhu.edu',  # URL link
            target="_blank"
        ),
        html.H1("Ethan Wright - Grazioso Salvare Dashboard")  # Unique identifier
    ]),

    html.Hr(),

    html.Div([
        # Radio buttons allow user to filter data by rescue type
        dcc.RadioItems(
            id='filter-type',
            options=[
                {'label': 'All (Reset)', 'value': 'RESET'},
                {'label': 'Water Rescue', 'value': 'WATER'},
                {'label': 'Mountain/Wilderness Rescue', 'value': 'MOUNTAIN'},
                {'label': 'Disaster/Tracking', 'value': 'DISASTER'}
            ],
            value='RESET',  # Default state
            labelStyle={'display': 'inline-block', 'margin-right': '20px'}
        )
    ]),

    html.Hr(),

    dash_table.DataTable(
        id='datatable-id',
        # Dynamically generate table columns from dataframe
        columns=[{"name": i, "id": i} for i in df.columns],
        # Load initial unfiltered data
        data=df.to_dict('records'),

        # Allow only one row selection (required for map updates)
        row_selectable="single",
        # Automatically select first row to prevent map errors
        selected_rows=[0],

        # User-friendly features
        page_size=10,           # Limits rows per page
        sort_action="native",   # Allows sorting
        filter_action="native", # Allows searching/filtering
        
        # Prevent horizontal overflow
        style_table={'overflowX': 'auto'}
    ),

    html.Br(),
    html.Hr(),

    # Charts + Map
    html.Div(className='row',
        style={'display': 'flex'},
        children=[
            html.Div(
                id='graph-id',
                className='col s12 m6',
            ),
            html.Div(
                id='map-id',
                className='col s12 m6',
            )
        ])
])

#############################################
# Interaction Between Components / Controller
#############################################

# Updates data table based on selected filter    
@app.callback(Output('datatable-id','data'),
              [Input('filter-type', 'value')])
def update_dashboard(filter_type):

    # Water Rescue filter
    if filter_type == "WATER":
        query = {
            "animal_type": "Dog",
            "breed": {"$regex": "Labrador|Chesapeake|Newfoundland"},
            "sex_upon_outcome": "Intact Female",
            "age_upon_outcome_in_weeks": {"$gte": 26, "$lte": 156}
        }

    # Mountain/Wilderness Rescue filter
    elif filter_type == "MOUNTAIN":
        query = {
            "animal_type": "Dog",
            "breed": {"$regex": "German Shepherd|Malamute|Sheepdog|Husky|Rottweiler"},
            "sex_upon_outcome": "Intact Male",
            "age_upon_outcome_in_weeks": {"$gte": 26, "$lte": 156}
        }

    # Disaster/Tracking filter
    elif filter_type == "DISASTER":
        query = {
            "animal_type": "Dog",
            "breed": {"$regex": "Doberman|German Shepherd|Golden Retriever|Bloodhound|Rottweiler"},
            "sex_upon_outcome": "Intact Male",
            "age_upon_outcome_in_weeks": {"$gte": 20, "$lte": 300}
        }

    # Reset (no filter)
    else:  # RESET
        query = {}

    # Retrieve filtered data from MongoDB
    data = pd.DataFrame.from_records(db.read(query))

    # Remove MongoDB ObjectID column (not supported in Dash table)
    if not data.empty and '_id' in data.columns:
        data.drop(columns=['_id'], inplace=True)

    # Return updated data to table
    return data.to_dict('records')

# Display the breeds of animal based on quantity represented in
# the data table
# Updates chart based on currently visible table data
@app.callback(
    Output('graph-id', "children"),
    [Input('datatable-id', "derived_virtual_data")])
def update_graphs(viewData):

    if viewData is None or len(viewData) == 0:
        return []

    dff = pd.DataFrame.from_dict(viewData)

    # Count breeds
    breed_counts = dff['breed'].value_counts()

    # Keep top 10, group rest as "Other"
    top_breeds = breed_counts.nlargest(10)
    other = breed_counts.iloc[10:].sum()

    if other > 0:
        top_breeds["Other"] = other

    return [
        dcc.Graph(
            figure=px.pie(
                names=top_breeds.index,
                values=top_breeds.values,
                title='Top Breed Distribution'
            )
        )
    ]
    
#This callback will highlight a cell on the data table when the user selects it
@app.callback(
    Output('datatable-id', 'style_data_conditional'),
    [Input('datatable-id', 'selected_columns')]
)
def update_styles(selected_columns):
    # Prevent crash when nothing is selected
    if selected_columns is None:
        return []

    return [{
        'if': {'column_id': i},
        'background_color': '#D2F3FF'
    } for i in selected_columns]


# This callback will update the geo-location chart for the selected data entry
# derived_virtual_data will be the set of data available from the datatable in the form of 
# a dictionary.
# derived_virtual_selected_rows will be the selected row(s) in the table in the form of
# a list. For this application, we are only permitting single row selection so there is only
# one value in the list.
# The iloc method allows for a row, column notation to pull data from the datatable
@app.callback(
    Output('map-id', "children"),
    [Input('datatable-id', "derived_virtual_data"),
     Input('datatable-id', "derived_virtual_selected_rows")])
def update_map(viewData, index):  
    if viewData is None or len(viewData) == 0:
        return []

    dff = pd.DataFrame.from_dict(viewData)

    if index is None or len(index) == 0:
        row = 0
    else:
        row = index[0]
        
    # Get the selected animal's coordinates
    latitude = dff.iloc[row]["location_lat"]
    longitude = dff.iloc[row]["location_long"]

    return [
        dl.Map(
            style={'width': '1000px', 'height': '500px'},
            center=[latitude, longitude],
            zoom=10,
            children=[
                dl.TileLayer(id="base-layer-id"),
                # Marker with tool tip and popup
                # Column 13 and 14 define the grid-coordinates for the map
                # Column 4 defines the breed for the animal
                # Column 9 defines the name of the animal
                dl.Marker
                    (position=[
                        dff.iloc[row]["location_lat"],
                        dff.iloc[row]["location_long"]
                    ],
                    children=[
                      
                    dl.Tooltip(str(dff.iloc[row]["breed"])),
                    dl.Popup([
                        html.H1("Animal Name"),
                        html.P(str(dff.iloc[row]["name"]))
                    ])
                    ])
            ])
    ]


# Run app and display result in jupyterlab mode, note, if you have previously run a prior app, the default port of 8050 may not be available, if so, try setting an alternate port.
if __name__ == "__main__":
    app.run(debug=True)



