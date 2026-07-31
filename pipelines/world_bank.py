from typing import Any

import requests


BASE_URL = "https://api.worldbank.org/v2"


def get_indicator_data(
    country_code: str,
    indicator_code: str,
    start_year: int = 2000,
    end_year: int = 2025,
) -> list[dict[str, Any]]:
    """
    Download historical indicator data from the World Bank API.

    Parameters
    ----------
    country_code:
        Three-letter World Bank or ISO country code, such as CAN or IND.

    indicator_code:
        World Bank indicator code, such as NY.GDP.MKTP.KD.ZG.

    start_year:
        First year to request.

    end_year:
        Last year to request.

    Returns
    -------
    list of dictionaries:
        One dictionary for each available yearly observation.
    """

    url = (
        f"{BASE_URL}/country/{country_code}"
        f"/indicator/{indicator_code}"
    )

    parameters = {
        "format": "json",
        "date": f"{start_year}:{end_year}",
        "per_page": 100,
    }

    try:
        response = requests.get(
            url,
            params=parameters,
            timeout=15,
        )

        response.raise_for_status()

    except requests.RequestException as error:
        raise RuntimeError(
            f"World Bank API request failed: {error}"
        ) from error

    api_response = response.json()

    # A successful World Bank response normally contains:
    # index 0 = metadata
    # index 1 = indicator observations
    if not isinstance(api_response, list) or len(api_response) < 2:
        return []

    observations = api_response[1]

    if observations is None:
        return []

    cleaned_data = []

    for observation in observations:
        value = observation.get("value")
        year = observation.get("date")

        # Ignore years where the API has no value.
        if value is None or year is None:
            continue

        cleaned_data.append(
            {
                "country": observation["country"]["value"],
                "country_code": observation.get("countryiso3code"),
                "indicator": observation["indicator"]["value"],
                "indicator_code": observation["indicator"]["id"],
                "year": int(year),
                "value": float(value),
            }
        )

    # World Bank results often arrive newest-first.
    # Sorting gives us oldest-to-newest values.
    cleaned_data.sort(key=lambda row: row["year"])

    return cleaned_data


def get_latest_indicator(
    country_code: str,
    indicator_code: str,
) -> dict[str, Any] | None:
    """
    Return the latest available observation for one indicator.
    """

    data = get_indicator_data(
        country_code=country_code,
        indicator_code=indicator_code,
    )

    if not data:
        return None

    return data[-1]