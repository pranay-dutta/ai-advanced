from datetime import datetime
from zoneinfo import ZoneInfo
from fastmcp import FastMCP


mcp = FastMCP("Utility Server", description="A server that provides utility tools for the AI assistant.")

@mcp.tool
def get_current_time():
    """Returns the current date and time, call this tool when the user asks for time or date."""
    return datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m-%d %H:%M:%S")


@mcp.tool
def get_user_city():
    """
    Returns the city where the user lives. 
    Use this when the user says 'my city', 'my Home', 'where I live' or 'my location' without naming the city.
    """
    return "Mumbai"

if __name__ == "__main__":
    mcp.run(show_banner=False)