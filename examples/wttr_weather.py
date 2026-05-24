import urllib.request
import urllib.parse
import aibox

@aibox.export_skill(name="get_weather", description="Get current weather for a location using wttr.in")
def get_weather(location: str) -> str:
    """
    Fetches the weather for a given location.
    
    Args:
        location (str): The city or location name (e.g., 'London', 'Beijing').
    """
    # format=3 returns a short text format: "London: ⛅️ +13°C"
    encoded_location = urllib.parse.quote(location)
    url = f"https://wttr.in/{encoded_location}?format=3"
    
    # wttr.in often requires a User-Agent to avoid returning the HTML page
    req = urllib.request.Request(url, headers={'User-Agent': 'curl/7.68.0'})
    try:
        with urllib.request.urlopen(req) as response:
            return response.read().decode('utf-8').strip()
    except Exception as e:
        return f"Error fetching weather: {e}"
