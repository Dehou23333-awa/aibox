import aibox

@aibox.export_skill(name="fetch_weather", description="Get weather for a city")
def fetch_weather(city: str, days: int = 1) -> dict:
    """Returns weather information.
    
    Args:
        city (str): The name of the city.
        days (int): Number of days to forecast.
    """
    return {"city": city, "days": days, "temperature": 25, "condition": "Sunny"}

@aibox.export_skill(description="Calculate sum of two numbers")
def add_numbers(a: int, b: int) -> int:
    """
    :param a: The first integer.
    :param b: The second integer.
    """
    return a + b

@aibox.export_skill(requires_approval=True, description="Delete a file")
def delete_file(filename: str) -> str:
    """Deletes a file from the system.
    
    Args:
        filename: The path of the file to delete.
    """
    return f"File {filename} deleted."
