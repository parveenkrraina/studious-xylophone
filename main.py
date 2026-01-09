import json
from typing import Dict, List
from os.path import abspath, dirname, join
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles


current_dir = dirname(abspath(__file__))
wellknown_path = join(current_dir, ".well-known")
historical_data = join(current_dir, "weather.json")

app = FastAPI()
app.mount("/.well-known", StaticFiles(directory=wellknown_path), name="static")


# load historical json data and serialize it:
with open(historical_data, "r") as f:
    data = json.load(f)

@app.get('/')
def root() -> RedirectResponse:
    """
    Allows to open the API documentation in the browser directly instead of
    requiring to open the /docs path.
    """
    return RedirectResponse(url='/docs', status_code=301)


@app.get('/countries')
def countries() -> List[str]:
    """List all countries included in the historical weather data."""
    return list(data.keys())


@app.get('/countries/{country}/cities')
def cities(country: str) -> List[str]:
    """
    Return the list of tracked cities for a given country.

    Raises:
        HTTPException: If the country is not present in the dataset.
    """
    try:
        return list(data[country].keys())
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Country not found") from exc


@app.get('/countries/{country}/{city}/{month}')
def monthly_average(country: str, city: str, month: str) -> Dict[str, int]:
    """Return the historical high/low averages for a city and month."""
    return data[country][city][month]

# Generate the OpenAPI schema:
openapi_schema = app.openapi()
with open(join(wellknown_path, "openapi.json"), "w") as f:
    json.dump(openapi_schema, f)