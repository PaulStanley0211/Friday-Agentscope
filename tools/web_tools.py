"""Web tools for Friday.

NOTE: These are demo implementations. See the comments in each function
for instructions on swapping in a real API (SerpAPI, OpenWeatherMap, etc.).
"""

import json
import datetime
from agentscope.tool import ToolResponse
from agentscope.message import TextBlock


def web_search(query: str, num_results: int = 5) -> ToolResponse:
    """Search the web for information on a given topic.

    Args:
        query (str):
            The search query string.
        num_results (int):
            Number of results to return (default 5, max 10).
    """
    # ── REAL IMPLEMENTATION ──────────────────────────────────────────────────
    # To use a real search API, uncomment and adapt:
    #
    # import requests
    # response = requests.get(
    #     "https://serpapi.com/search",
    #     params={"q": query, "num": num_results, "api_key": os.environ["SERPAPI_KEY"]}
    # )
    # results = response.json().get("organic_results", [])
    # lines = [f"{i+1}. {r['title']}\n   {r['link']}\n   {r.get('snippet','')}"
    #          for i, r in enumerate(results[:num_results])]
    # return ToolResponse(content=[TextBlock(type="text", text="\n\n".join(lines))])
    # ─────────────────────────────────────────────────────────────────────────

    # Demo stub
    demo_results = [
        {
            "title": f"Best practices for {query} — Official Docs",
            "url": f"https://docs.example.com/{query.replace(' ', '-')}",
            "snippet": f"A comprehensive guide covering {query} from beginner to advanced level.",
        },
        {
            "title": f"{query} explained with examples",
            "url": f"https://realpython.com/{query.replace(' ', '-')}",
            "snippet": f"Learn {query} step by step with real-world code examples.",
        },
        {
            "title": f"GitHub — awesome-{query.split()[0].lower()}",
            "url": f"https://github.com/topics/{query.replace(' ', '-')}",
            "snippet": f"Curated list of {query} resources, libraries and tutorials.",
        },
    ]

    lines = [
        f"{i+1}. {r['title']}\n   🔗 {r['url']}\n   {r['snippet']}"
        for i, r in enumerate(demo_results[:num_results])
    ]
    note = "\n\n[DEMO MODE — swap in a real API (e.g. SerpAPI) in tools/web_tools.py]"
    return ToolResponse(
        content=[TextBlock(type="text", text=f"Search results for '{query}':\n\n" + "\n\n".join(lines) + note)]
    )


def get_weather(city: str, units: str = "metric") -> ToolResponse:
    """Get the current weather for a city.

    Args:
        city (str):
            City name (e.g. 'Berlin', 'Stuttgart', 'New York').
        units (str):
            Unit system — 'metric' (Celsius) or 'imperial' (Fahrenheit). Default: metric.
    """
    # ── REAL IMPLEMENTATION ──────────────────────────────────────────────────
    # import requests
    # resp = requests.get(
    #     "https://api.openweathermap.org/data/2.5/weather",
    #     params={"q": city, "units": units, "appid": os.environ["OPENWEATHER_KEY"]}
    # )
    # data = resp.json()
    # temp = data["main"]["temp"]
    # desc = data["weather"][0]["description"]
    # humidity = data["main"]["humidity"]
    # wind = data["wind"]["speed"]
    # unit_sym = "°C" if units == "metric" else "°F"
    # text = (f"Weather in {city}: {desc}, {temp}{unit_sym}, "
    #         f"humidity {humidity}%, wind {wind} m/s")
    # return ToolResponse(content=[TextBlock(type="text", text=text)])
    # ─────────────────────────────────────────────────────────────────────────

    # Demo stub
    unit_sym = "°C" if units == "metric" else "°F"
    demo_temp = 18 if units == "metric" else 64
    data = {
        "city": city,
        "temperature": f"{demo_temp}{unit_sym}",
        "description": "Partly cloudy",
        "humidity": "62%",
        "wind": "12 km/h NW",
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    text = (
        f"Weather in {city} [{data['timestamp']}]\n"
        f"  {data['description']}, {data['temperature']}\n"
        f"  Humidity: {data['humidity']}  Wind: {data['wind']}\n\n"
        "[DEMO MODE — add your OpenWeatherMap API key in tools/web_tools.py]"
    )
    return ToolResponse(content=[TextBlock(type="text", text=text)])