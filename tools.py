
import requests
import time
import re
from urllib.parse import urlparse


# Check website status
def check_status(url):
    try:
        with requests.get(
            url,
            timeout=5,
            allow_redirects=True
        ) as response:

            status_code = response.status_code

            if 200 <= status_code < 400:
                message = "Website is responding successfully"
            else:
                message = "Website returned an HTTP error"

            return {
                "status_code": status_code,
                "message": message
            }

    except requests.exceptions.Timeout:
        return {"error": "Website request timed out"}

    except requests.exceptions.RequestException as error:
        return {"error": f"Website request failed: {error}"}


# Check response time
def check_response_time(url):
    try:
        start = time.perf_counter()

        with requests.get(url, timeout=5) as response:
            status_code = response.status_code

        end = time.perf_counter()

        return {
            "response_time": round(end - start, 3),
            "unit": "seconds",
            "status_code": status_code
        }

    except requests.exceptions.Timeout:
        return {"error": "Website request timed out"}

    except requests.exceptions.RequestException as error:
        return {"error": f"Could not measure response time: {error}"}


# Validate URL
def validate_url(url):
    try:
        parsed_url = urlparse(url)

        if (
            parsed_url.scheme in ["http", "https"]
            and parsed_url.hostname
            and (
                "." in parsed_url.hostname
                or parsed_url.hostname == "localhost"
            )
            and not re.search(r"\s", url)
        ):
            _ = parsed_url.port
            return True

        return False

    except ValueError:
        return False


# Available tools
tools = {
    "check_status": check_status,
    "check_response_time": check_response_time
}
