"""Dash callbacks for the Grazioso Salvare animal shelter dashboard.

Connects filter controls and table interactions to database results,
summary statistics, breed charts, map markers, and animal details.
"""

import logging

import dash_leaflet as dl
import pandas as pd
import plotly.express as px
from dash import Input, Output, ctx, dcc, html

from filters import build_rescue_query


logger = logging.getLogger(__name__)

# Map defaults and the maximum number of markers shown at once.
DEFAULT_MAP_CENTER = [30.75, -97.48]
DEFAULT_MAP_ZOOM = 9
SELECTED_MAP_ZOOM = 11
MAX_MAP_ANIMALS = 1000

HIDDEN_ERROR_STYLE = {"display": "none"}
VISIBLE_ERROR_STYLE = {
    "display": "block",
    "color": "#842029",
    "backgroundColor": "#f8d7da",
    "padding": "12px",
    "marginBottom": "10px",
    "borderRadius": "6px",
}


def empty_feature_collection():
    """Return GeoJSON containing no animal locations."""
    return {"type": "FeatureCollection", "features": []}


def display_name(animal):
    """Return a readable name when the dataset has a missing animal name."""
    name = animal.get("name")
    if pd.isna(name) or not str(name).strip():
        return "Unnamed Animal"
    return str(name)


def register_callbacks(app, db):
    """Register dashboard callbacks using the shared database connection."""

    # Filter controls drive the table and the database error notification.
    @app.callback(
        Output("datatable-id", "data"),
        Output("database-error", "children"),
        Output("database-error", "style"),
        Input("filter-type", "value"),
        Input("animal-type-filter", "value"),
        Input("age-range-filter", "value"),
    )
    def update_dashboard(filter_type, animal_type, age_range):
        """Query matching animals and report database failures to the UI."""
        query = build_rescue_query(filter_type, animal_type, age_range)

        # None represents an incompatible combination, not a database error.
        if query is None:
            return [], "", HIDDEN_ERROR_STYLE

        try:
            records = db.read(query)
            dataframe = pd.DataFrame.from_records(records)
            # MongoDB ObjectId values are not JSON serializable by Dash.
            dataframe.drop(columns=["_id"], inplace=True, errors="ignore")
            return dataframe.to_dict("records"), "", HIDDEN_ERROR_STYLE
        except Exception:
            logger.exception("Failed to retrieve animal records")
            return (
                [],
                "Unable to retrieve animal records. Please check the database connection.",
                VISIBLE_ERROR_STYLE,
            )

    # The breed chart follows native DataTable sorting and filtering.
    @app.callback(
        Output("graph-id", "children"),
        Input("datatable-id", "derived_virtual_data"),
    )
    def update_graphs(view_data):
        """Display the ten most frequent breeds and group remaining breeds."""
        if not view_data:
            return []

        dataframe = pd.DataFrame(view_data)
        breed_counts = dataframe["breed"].value_counts()
        top_breeds = breed_counts.nlargest(10).copy()
        other_count = breed_counts.iloc[10:].sum()
        if other_count > 0:
            top_breeds["Other"] = other_count

        return [
            dcc.Graph(
                figure=px.pie(
                    names=top_breeds.index,
                    values=top_breeds.values,
                    title="Top Breed Distribution",
                )
            )
        ]

    @app.callback(
        Output("summary-id", "children"),
        Input("datatable-id", "derived_virtual_data"),
    )
    def update_summary(view_data):
        """Summarize the records currently visible after table filtering."""
        if view_data is None:
            return "Loading animal statistics..."
        if not view_data:
            return "No animals match the selected filters."

        dataframe = pd.DataFrame(view_data)
        total_animals = len(dataframe)

        # Convert invalid ages to NaN, then exclude missing/negative values.
        ages = pd.to_numeric(dataframe["age_upon_outcome_in_weeks"], errors="coerce")
        valid_ages = ages[ages >= 0]
        age_display = (
            f"{valid_ages.mean() / 52:.1f} years"
            if not valid_ages.empty
            else "Unavailable"
        )

        animal_counts = dataframe["animal_type"].value_counts()
        most_common_type = (
            animal_counts.idxmax() if not animal_counts.empty else "Unavailable"
        )

        return html.Div([
            html.H3("Animal Statistics"),
            html.P(f"Total matching animals: {total_animals:,}"),
            html.P(f"Average age: {age_display}"),
            html.P(f"Most common animal type: {most_common_type}"),
        ])

    @app.callback(
        Output("datatable-id", "style_data_conditional"),
        Input("datatable-id", "selected_columns"),
    )
    def update_styles(selected_columns):
        """Highlight any selected DataTable columns."""
        return [
            {"if": {"column_id": column}, "background_color": "#D2F3FF"}
            for column in (selected_columns or [])
        ]

    @app.callback(
        Output("animal-geojson", "data"),
        Output("selected-marker-layer", "children"),
        Output("map-id", "center"),
        Output("map-id", "zoom"),
        Input("datatable-id", "derived_virtual_data"),
        Input("datatable-id", "derived_virtual_selected_rows"),
    )
    def update_map(view_data, selected_rows):
        """Update clustered animal locations and highlight the selected row."""
        if not view_data:
            return empty_feature_collection(), [], DEFAULT_MAP_CENTER, DEFAULT_MAP_ZOOM

        dataframe = pd.DataFrame(view_data)

        # Capture the selected row BEFORE dropping invalid locations: the
        # DataTable row index refers to the original, unfiltered row order.
        selected_animal = None
        if selected_rows and 0 <= selected_rows[0] < len(dataframe):
            selected_animal = dataframe.iloc[selected_rows[0]]

        # GeoJSON coordinates must be numeric and within valid lat/lon bounds.
        dataframe["location_lat"] = pd.to_numeric(
            dataframe["location_lat"], errors="coerce"
        )
        dataframe["location_long"] = pd.to_numeric(
            dataframe["location_long"], errors="coerce"
        )
        dataframe = dataframe[
            dataframe["location_lat"].between(-90, 90)
            & dataframe["location_long"].between(-180, 180)
        ]
        if dataframe.empty:
            return empty_feature_collection(), [], DEFAULT_MAP_CENTER, DEFAULT_MAP_ZOOM

        # Limit markers to keep the map responsive with large result sets.
        map_data = dataframe.head(MAX_MAP_ANIMALS)
        features = []
        for _, animal in map_data.iterrows():
            features.append({
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    # GeoJSON uses [longitude, latitude], unlike Leaflet.
                    "coordinates": [
                        float(animal["location_long"]),
                        float(animal["location_lat"]),
                    ],
                },
                "properties": {
                    "name": display_name(animal),
                    "animal_type": str(animal.get("animal_type", "Unknown")),
                    "breed": str(animal.get("breed", "Unknown")),
                },
            })

        geojson_data = {"type": "FeatureCollection", "features": features}
        selected_marker = None

        # The selected row gets its own marker, even if it falls outside
        # the first 1,000 clustered map points.
        if selected_animal is not None:
            latitude = pd.to_numeric(
                selected_animal.get("location_lat"), errors="coerce"
            )
            longitude = pd.to_numeric(
                selected_animal.get("location_long"), errors="coerce"
            )
            if (
                pd.notna(latitude)
                and pd.notna(longitude)
                and -90 <= latitude <= 90
                and -180 <= longitude <= 180
            ):
                selected_marker = dl.Marker(
                    position=[float(latitude), float(longitude)],
                    children=[
                        dl.Tooltip("Selected Animal"),
                        dl.Popup([
                            html.H4(display_name(selected_animal)),
                            html.P(
                                f"Type: {selected_animal.get('animal_type', 'Unknown')}"
                            ),
                            html.P(
                                f"Breed: {selected_animal.get('breed', 'Unknown')}"
                            ),
                        ]),
                    ],
                )

        if selected_marker is not None:
            center = [float(latitude), float(longitude)]
            zoom = SELECTED_MAP_ZOOM
        else:
            center = [
                float(map_data["location_lat"].mean()),
                float(map_data["location_long"].mean()),
            ]
            zoom = DEFAULT_MAP_ZOOM

        return (
            geojson_data,
            [selected_marker] if selected_marker is not None else [],
            center,
            zoom,
        )

    @app.callback(
        Output("animal-details", "children"),
        Input("animal-geojson", "clickData"),
        Input("animal-geojson", "data"),
    )
    def display_animal_details(click_data, geojson_data):
        """Show clicked animal details; clear stale details on map updates."""
        features = geojson_data.get("features", []) if geojson_data else []
        if not features:
            return "No animal details available."

        # A changed GeoJSON dataset invalidates the previously clicked animal.
        if "animal-geojson.data" in ctx.triggered_prop_ids:
            return "Click an animal marker to view its details."

        if not click_data:
            return "Click an animal marker to view its details."

        properties = click_data.get("properties", {})
        return html.Div([
            html.H4(properties.get("name", "Unnamed Animal")),
            html.P(f"Animal Type: {properties.get('animal_type', 'Unknown')}"),
            html.P(f"Breed: {properties.get('breed', 'Unknown')}"),
        ])
