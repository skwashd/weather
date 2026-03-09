"""Fetch and display current weather."""

import json
import sys
import urllib.request
from urllib.error import URLError

# Edit configuration for your location here:
LATITUDE = -35.2802
LONGITUDE = 149.1310
LOCATION_NAME = "Canberra, Australia"

# Open-Meteo API endpoint
API_URL = (
    "https://api.open-meteo.com/v1/forecast"
    f"?latitude={LATITUDE}&longitude={LONGITUDE}"
    "&current=temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code"
)

# ANSI color codes
RESET = "\033[0m"
BOLD = "\033[1m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
CYAN = "\033[36m"
WHITE = "\033[37m"
BRIGHT_YELLOW = "\033[93m"
BRIGHT_BLUE = "\033[94m"
BRIGHT_CYAN = "\033[96m"
BRIGHT_WHITE = "\033[97m"
GRAY = "\033[90m"

# WMO weather code descriptions and ASCII art
# https://open-meteo.com/en/docs
WMO_CODES: dict[int, tuple[str, str, str]] = {
    0: ("Clear sky", "sun", BRIGHT_YELLOW),
    1: ("Mainly clear", "sun", BRIGHT_YELLOW),
    2: ("Partly cloudy", "partial_cloud", YELLOW),
    3: ("Overcast", "cloud", WHITE),
    45: ("Foggy", "fog", GRAY),
    48: ("Depositing rime fog", "fog", GRAY),
    51: ("Light drizzle", "drizzle", BRIGHT_BLUE),
    53: ("Moderate drizzle", "drizzle", BRIGHT_BLUE),
    55: ("Dense drizzle", "drizzle", BLUE),
    56: ("Light freezing drizzle", "drizzle", BRIGHT_CYAN),
    57: ("Dense freezing drizzle", "drizzle", CYAN),
    61: ("Slight rain", "rain", BRIGHT_BLUE),
    63: ("Moderate rain", "rain", BLUE),
    65: ("Heavy rain", "rain", BLUE),
    66: ("Light freezing rain", "rain", BRIGHT_CYAN),
    67: ("Heavy freezing rain", "rain", CYAN),
    71: ("Slight snowfall", "snow", BRIGHT_WHITE),
    73: ("Moderate snowfall", "snow", BRIGHT_WHITE),
    75: ("Heavy snowfall", "snow", WHITE),
    77: ("Snow grains", "snow", BRIGHT_WHITE),
    80: ("Slight rain showers", "rain", BRIGHT_BLUE),
    81: ("Moderate rain showers", "rain", BLUE),
    82: ("Violent rain showers", "rain", BLUE),
    85: ("Slight snow showers", "snow", BRIGHT_WHITE),
    86: ("Heavy snow showers", "snow", WHITE),
    95: ("Thunderstorm", "storm", BRIGHT_YELLOW),
    96: ("Thunderstorm with slight hail", "storm", BRIGHT_YELLOW),
    99: ("Thunderstorm with heavy hail", "storm", BRIGHT_YELLOW),
}

ASCII_ART: dict[str, list[str]] = {
    "sun": [
        r"    \   /    ",
        r"     .-.     ",
        r"  - (   ) -  ",
        r"     `-'     ",
        r"    /   \    ",
    ],
    "partial_cloud": [
        r"   \  /      ",
        r" _ /\"\"-.    ",
        r"   \_(   ).  ",
        r"   /(___(__)  ",
        r"             ",
    ],
    "cloud": [
        r"             ",
        r"     .--.    ",
        r"  .-(    ).  ",
        r" (___.__)__) ",
        r"             ",
    ],
    "fog": [
        r"             ",
        r"  _ - _ - _  ",
        r"   _ - _ -   ",
        r"  _ - _ - _  ",
        r"             ",
    ],
    "drizzle": [
        r"     .--.    ",
        r"  .-(    ).  ",
        r" (___.__)__) ",
        r"   ,  ,  ,   ",
        r"  ,  ,  ,    ",
    ],
    "rain": [
        r"     .--.    ",
        r"  .-(    ).  ",
        r" (___.__)__) ",
        r"  /  /  /  / ",
        r" /  /  /  /  ",
    ],
    "snow": [
        r"     .--.    ",
        r"  .-(    ).  ",
        r" (___.__)__) ",
        r"   *  *  *   ",
        r"  *  *  *    ",
    ],
    "storm": [
        r"     .--.    ",
        r"  .-(    ).  ",
        r" (___.__)__) ",
        r"   ⚡⚡⚡   ",
        r"  /  /  /  / ",
    ],
}


def get_weather_info(code: int) -> tuple[str, list[str], str]:
    """Look up weather description, ASCII art, and color for a WMO code.

    Args:
        code: WMO weather interpretation code.

    Returns:
        A tuple of (description, ascii_art_lines, ansi_color).
    """
    description, art_key, color = WMO_CODES.get(code, ("Unknown", "cloud", WHITE))
    return description, ASCII_ART[art_key], color


def fetch_weather() -> dict[str, object]:
    """Fetch current weather data from the Open-Meteo API.

    Returns:
        The parsed JSON response as a dictionary.

    Raises:
        SystemExit: If the network request fails.
    """
    try:
        with urllib.request.urlopen(API_URL, timeout=10) as response:  # noqa: S310
            data: dict[str, object] = json.loads(response.read().decode())
    except URLError as exc:
        print(f"Error fetching weather data: {exc}", file=sys.stderr)
        sys.exit(1)
    return data


def render_report(data: dict[str, object]) -> str:
    """Render a colored ASCII art weather report.

    Args:
        data: Parsed JSON response from Open-Meteo.

    Returns:
        The formatted weather report string.
    """
    current: dict[str, object] = data["current"]  # type: ignore[assignment]

    temperature = current["temperature_2m"]
    humidity = current["relative_humidity_2m"]
    wind_speed = current["wind_speed_10m"]
    weather_code = int(current["weather_code"])  # type: ignore[arg-type]

    description, art_lines, art_color = get_weather_info(weather_code)

    width = 40
    border = f"{CYAN}{'─' * width}{RESET}"

    lines: list[str] = []
    lines.append(border)
    lines.append(f"{BOLD}{BRIGHT_CYAN}  Weather in {LOCATION_NAME}{RESET}")
    lines.append(border)
    lines.append("")

    for art_line in art_lines:
        lines.append(f"  {art_color}{art_line}{RESET}")

    lines.append("")
    lines.append(f"  {BOLD}{art_color}{description}{RESET}")
    lines.append("")
    lines.append(f"  {BRIGHT_CYAN}Temperature:  {BRIGHT_WHITE}{temperature}°C{RESET}")
    lines.append(f"  {BRIGHT_CYAN}Humidity:     {BRIGHT_WHITE}{humidity}%{RESET}")
    lines.append(f"  {BRIGHT_CYAN}Wind Speed:   {BRIGHT_WHITE}{wind_speed} km/h{RESET}")
    lines.append("")
    lines.append(border)

    return "\n".join(lines)


def main() -> None:
    """Fetch and print the current weather report."""
    data = fetch_weather()
    report = render_report(data)
    print(report)


if __name__ == "__main__":
    main()
