"""
Grazioso Salvare Dashboard Layout.

Defines the visual components of the animal shelter dashboard,
including rescue filters, animal statistics, data table,
breed distribution chart, interactive map, and animal details.
"""

import base64
from pathlib import Path

import dash_leaflet as dl
from dash import dash_table, dcc, html


# --------------------------------------------------
# Dashboard Configuration
# --------------------------------------------------

# Logo file stored in the project directory.
LOGO_PATH = Path(__file__).resolve().parent / "Grazioso Salvare Logo.png"

# Default map location and zoom level.
DEFAULT_MAP_CENTER = [30.75, -97.48]
DEFAULT_MAP_ZOOM = 9


# --------------------------------------------------
# Dashboard Layout
# --------------------------------------------------

def create_layout(df):
    """
    Create the dashboard's visual layout.

    Args:
        df (pandas.DataFrame): Initial animal records
            retrieved from MongoDB.

    Returns:
        dash.html.Div: Container holding all dashboard
            components.
    """

    # Encode the logo so it can be displayed directly
    # in the browser without a separate image request.
    with open(LOGO_PATH, "rb") as image_file:
        encoded_image = base64.b64encode(
            image_file.read()
        ).decode("utf-8")

    logo_source = f"data:image/png;base64,{encoded_image}"

    return html.Div([

        # --------------------------------------------------
        # Header and Logo
        # --------------------------------------------------

        html.Center([
            html.A(
                html.Img(
                    src=logo_source,
                    style={"height": "200px"}
                ),
                href="https://www.snhu.edu",
                target="_blank"
            ),
            html.H1("Ethan Wright - Grazioso Salvare Dashboard")
        ]),

        html.Hr(),

        # --------------------------------------------------
        # Rescue Category Filter
        # --------------------------------------------------

        # Store database-generated statistics for the
        # chart and summary callbacks.
        dcc.Store(
            id="database-statistics",
            storage_type="memory"
        ),


        # Radio buttons allow users to select a predefined
        # rescue category or reset to all animal records.
        dcc.RadioItems(
            id="filter-type",
            options=[
                {"label": "All (Reset)", "value": "RESET"},
                {"label": "Water Rescue", "value": "WATER"},
                {
                    "label": "Mountain/Wilderness Rescue",
                    "value": "MOUNTAIN"
                },
                {
                    "label": "Disaster/Tracking",
                    "value": "DISASTER"
                }
            ],
            value="RESET",
            labelStyle={
                "display": "inline-block",
                "marginRight": "20px"
            }
        ),

        # --------------------------------------------------
        # Animal Type Filter
        # --------------------------------------------------

        html.Div([
            html.Label("Animal Type:"),

            dcc.Dropdown(
                id="animal-type-filter",
                options=[
                    {"label": "All Animals", "value": "ALL"},
                    {"label": "Dogs", "value": "Dog"},
                    {"label": "Cats", "value": "Cat"},
                    {"label": "Birds", "value": "Bird"},
                    {"label": "Livestock", "value": "Livestock"},
                    {"label": "Other", "value": "Other"}
                ],
                value="ALL",
                clearable=False
            )
        ]),

        # --------------------------------------------------
        # Age Range Filter
        # --------------------------------------------------

        html.Div([
            html.Label("Age Range:"),

            dcc.Dropdown(
                id="age-range-filter",
                options=[
                    {"label": "All Ages", "value": "ALL"},
                    {
                        "label": "Under 6 Months",
                        "value": "UNDER_6_MONTHS"
                    },
                    {
                        "label": "6 Months to 2 Years",
                        "value": "6_MONTHS_TO_2_YEARS"
                    },
                    {
                        "label": "2 to 5 Years",
                        "value": "2_TO_5_YEARS"
                    },
                    {
                        "label": "Over 5 Years",
                        "value": "OVER_5_YEARS"
                    }
                ],
                value="ALL",
                clearable=False
            )
        ]),

        html.Hr(),

        # --------------------------------------------------
        # Database Error Message
        # --------------------------------------------------

        # Hidden by default. The database callback displays
        # this message if an animal query fails.
        html.Div(
            id="database-error",
            style={
                "color": "#842029",
                "backgroundColor": "#f8d7da",
                "padding": "12px",
                "marginBottom": "10px",
                "borderRadius": "6px",
                "display": "none"
            }
        ),

        # --------------------------------------------------
        # Animal Summary Statistics
        # --------------------------------------------------

        # Updated automatically based on the records
        # currently visible in the data table.
        html.Div(
            id="summary-id",
            children="Loading animal statistics...",
            style={
                "padding": "15px",
                "marginBottom": "15px",
                "backgroundColor": "#f0f0f0",
                "borderRadius": "8px"
            }
        ),

        # --------------------------------------------------
        # Animal Data Table
        # --------------------------------------------------

        dash_table.DataTable(
            id="datatable-id",

            # Generate columns from the initial dataset.
            columns=[
                {"name": column, "id": column}
                for column in df.columns
            ],

            # Populate the table with initial animal records.
            data=df.to_dict("records"),

            # Allow a single animal to be selected for
            # highlighting and location display on the map.
            row_selectable="single",
            selected_rows=[0],

            # Enable pagination, sorting, and filtering.
            page_size=10,
            sort_action="native",
            filter_action="native",

            # Allow horizontal scrolling for wide datasets.
            style_table={"overflowX": "auto"}
        ),

        html.Br(),
        html.Hr(),

        # --------------------------------------------------
        # Breed Chart and Interactive Map
        # --------------------------------------------------

        html.Div(
            className="row",
            style={"display": "flex"},
            children=[

                # Breed distribution chart.
                # Its contents are generated by callbacks.py.
                html.Div(
                    id="graph-id",
                    className="col s12 m6"
                ),

                # Map and animal information panel.
                html.Div(
                    className="col s12 m6",
                    style={
                        "width": "50%",
                        "minWidth": "350px"
                    },
                    children=[

                        # Interactive map displaying animal
                        # locations and clustered markers.
                        dl.Map(
                            id="map-id",
                            children=[
                                dl.TileLayer(),

                                # Permanent GeoJSON component.
                                # Callbacks update its data rather
                                # than recreating the map.
                                dl.GeoJSON(
                                    id="animal-geojson",
                                    data={
                                        "type": "FeatureCollection",
                                        "features": []
                                    },
                                    cluster=True,
                                    zoomToBounds=False
                                ),

                                # Displays the animal selected
                                # from the data table.
                                dl.LayerGroup(
                                    id="selected-marker-layer"
                                )
                            ],
                            center=DEFAULT_MAP_CENTER,
                            zoom=DEFAULT_MAP_ZOOM,
                            style={
                                "width": "100%",
                                "height": "500px"
                            }
                        ),

                        # Displays information about an animal
                        # when its map marker is clicked.
                        html.Div(
                            id="animal-details",
                            children=(
                                "Click an animal marker "
                                "to view its details."
                            ),
                            style={
                                "padding": "12px",
                                "marginTop": "10px",
                                "backgroundColor": "#f0f0f0",
                                "borderRadius": "8px"
                            }
                        )
                    ]
                )
            ]
        )
    ])
