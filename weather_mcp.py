from typing import Any  # Provides the Any type for flexible JSON typing
import httpx  # Async HTTP client for making network requests
from mcp.server.fastmcp import FastMCP  # Minimal MCP server framework
from mcp.server.fastmcp.utilities.logging import get_logger  # at top
logger = get_logger(__name__)


# Create an MCP server instance named "weather"
mcp = FastMCP("weather")

# Register this function as an MCP tool callable by clients with 
# the name "get_weather" that expects a city name as an argument
@mcp.tool()
async def get_weather(city: str) -> str:
    """Get the current weather for a city.

    Args:
        city: Name of the city (e.g. "New York").

    Returns a human‑readable summary of the weather.
    """
    # Construct wttr.in endpoint; format=j1 requests JSON
    url = f"https://wttr.in/{city}?format=j1"
    
    # Create a short‑lived async HTTP client and perform the GET request
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, timeout=10.0)  # 10s timeout to avoid hanging
        data: dict[str, Any] = resp.json()  # Parse JSON body into a Python dict

    # Basic validation: ensure expected key exists
    if not data or "current_condition" not in data:
        return f"Could not retrieve weather for {city}."

    # Extract current conditions from the first entry
    cond = data["current_condition"][0]
    condition = cond["weatherDesc"][0]["value"]  # Human description, e.g., "Partly cloudy"
    temp_f = cond["temp_F"]  # Temperature in Fahrenheit (string as returned by API)
    humidity = cond["humidity"]  # Relative humidity percentage
    wind_mph = cond["windspeedMiles"]  # Wind speed in miles per hour

    # Return a compact, human‑readable summary
    return (
        f"{city.title()}: {condition}, {temp_f}°F, "
        f"humidity {humidity}%, wind {wind_mph} mph"
    )

# If executed directly (not imported), run the MCP server over stdio
if __name__ == "__main__":
    mcp.run(transport="stdio")  # Start stdio transport for MCP clients
