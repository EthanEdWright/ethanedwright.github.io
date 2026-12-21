"""
Animal Rescue Filtering Module.

Builds MongoDB queries based on the rescue category,
animal type, and age range selected by the user.
"""


# --------------------------------------------------
# Rescue Category Configuration
# --------------------------------------------------

# Each rescue category defines the breed, sex, and age
# requirements used to identify eligible rescue dogs.
RESCUE_FILTERS = {
    "WATER": {
        "animal_type": "Dog",
        "breed": {
            "$regex": "Labrador|Chesapeake|Newfoundland"
        },
        "sex_upon_outcome": "Intact Female",
        "age_upon_outcome_in_weeks": {
            "$gte": 26,
            "$lte": 156
        }
    },
    "MOUNTAIN": {
        "animal_type": "Dog",
        "breed": {
            "$regex": "German Shepherd|Malamute|Sheepdog|Husky|Rottweiler"
        },
        "sex_upon_outcome": "Intact Male",
        "age_upon_outcome_in_weeks": {
            "$gte": 26,
            "$lte": 156
        }
    },
    "DISASTER": {
        "animal_type": "Dog",
        "breed": {
            "$regex": "Doberman|German Shepherd|Golden Retriever|Bloodhound|Rottweiler"
        },
        "sex_upon_outcome": "Intact Male",
        "age_upon_outcome_in_weeks": {
            "$gte": 20,
            "$lte": 300
        }
    }
}


# --------------------------------------------------
# Age Range Configuration
# --------------------------------------------------

# Age values are stored in MongoDB as weeks.
# Inclusive lower bounds and exclusive upper bounds
# prevent gaps or overlaps between age categories.
AGE_RANGES = {
    "UNDER_6_MONTHS": {
        "$gte": 0,
        "$lt": 26
    },
    "6_MONTHS_TO_2_YEARS": {
        "$gte": 26,
        "$lt": 104
    },
    "2_TO_5_YEARS": {
        "$gte": 104,
        "$lt": 260
    },
    "OVER_5_YEARS": {
        "$gte": 260
    }
}


# --------------------------------------------------
# MongoDB Query Builder
# --------------------------------------------------

def build_rescue_query(filter_type, animal_type="ALL", age_range="ALL"):
    """
    Build a MongoDB query from the selected dashboard filters.

    Args:
        filter_type (str): Rescue category (WATER, MOUNTAIN,
            DISASTER, or RESET).
        animal_type (str): Selected animal type or ALL.
        age_range (str): Selected age range or ALL.

    Returns:
        dict: MongoDB query containing the selected conditions.
        None: If an animal type conflicts with a dog-only
            rescue category.
    """

    # Retrieve the selected rescue category's requirements.
    # Copy the dictionary to avoid modifying the shared
    # configuration when additional filters are applied.
    query = {
        key: value.copy() if isinstance(value, dict) else value
        for key, value in RESCUE_FILTERS.get(filter_type, {}).items()
    }

    # --------------------------------------------------
    # Animal Type Filtering
    # --------------------------------------------------

    if filter_type != "RESET":
        # Rescue categories are restricted to dogs.
        # An incompatible animal type produces no results.
        if animal_type not in ("ALL", "Dog"):
            return None

    elif animal_type != "ALL":
        # When no rescue category is selected, allow
        # filtering by any supported animal type.
        query["animal_type"] = animal_type

    # --------------------------------------------------
    # Age Range Filtering
    # --------------------------------------------------

    if age_range != "ALL":
        age_query = AGE_RANGES.get(age_range)

        if age_query:
            if "age_upon_outcome_in_weeks" in query:
                # Rescue categories already define age limits.
                # Use $and to enforce both sets of conditions.
                existing_age_query = query.pop(
                    "age_upon_outcome_in_weeks"
                )

                query["$and"] = [
                    {
                        "age_upon_outcome_in_weeks":
                            existing_age_query
                    },
                    {
                        "age_upon_outcome_in_weeks":
                            age_query.copy()
                    }
                ]

            else:
                # No existing rescue age restriction.
                # Apply the selected age range directly.
                query["age_upon_outcome_in_weeks"] = (
                    age_query.copy()
                )

    return query
