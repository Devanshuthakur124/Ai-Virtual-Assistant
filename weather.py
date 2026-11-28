import requests


def Weather(city="Varanasi"):
    """Fetch current weather for the given city and return a short summary string."""
    url = f"https://wttr.in/{city}?format=j1"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        current = data["current_condition"][0]
        temp = current["temp_C"]
        desc = current["weatherDesc"][0]["value"]
        return f"{temp} C {desc}"
    except (requests.RequestException, KeyError, IndexError, ValueError):
        return "Unable to fetch weather right now."


  
