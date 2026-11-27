
import requests
import json


def detect_intent_with_llm(user_request):

    prompt = f"""
You classify requests for a website monitoring agent.

Analyse the user's request and return four fields.

1. request_type:
   MONITORING - A new website status or speed check.
   HISTORY - Retrieve or compare previous measurements.
   UNRELATED - A request unrelated to website monitoring.

2. check_status:
   true if the user wants to check whether the website
   is online, reachable, available or responding.
   Otherwise false.

3. measure_speed:
   true if the user wants a new response-time or
   loading-time measurement.
   Otherwise false.

4. speed_excluded:
   true if the user explicitly says only to check
   availability or says not to measure speed.
   Otherwise false.

CLASSIFICATION EXAMPLES:

Can visitors open my website?
{{"request_type":"MONITORING","check_status":true,"measure_speed":false,"speed_excluded":false}}

Check website status
{{"request_type":"MONITORING","check_status":true,"measure_speed":false,"speed_excluded":false}}

Check website status and response time
{{"request_type":"MONITORING","check_status":true,"measure_speed":true,"speed_excluded":false}}

Check response time
{{"request_type":"MONITORING","check_status":false,"measure_speed":true,"speed_excluded":false}}

Check website speed
{{"request_type":"MONITORING","check_status":false,"measure_speed":true,"speed_excluded":false}}

Check website availability
{{"request_type":"MONITORING","check_status":true,"measure_speed":false,"speed_excluded":false}}

How long does a page take to appear?
{{"request_type":"MONITORING","check_status":false,"measure_speed":true,"speed_excluded":false}}

Check availability and loading speed.
{{"request_type":"MONITORING","check_status":true,"measure_speed":true,"speed_excluded":false}}

Check if visitors can reach the site and measure
how long it takes to load.
{{"request_type":"MONITORING","check_status":true,"measure_speed":true,"speed_excluded":false}}

Tell me if the site is online and how quickly it responds.
{{"request_type":"MONITORING","check_status":true,"measure_speed":true,"speed_excluded":false}}

Evaluate availability and loading performance together.
{{"request_type":"MONITORING","check_status":true,"measure_speed":true,"speed_excluded":false}}

Only check whether the website is reachable. Don't time it.
{{"request_type":"MONITORING","check_status":true,"measure_speed":false,"speed_excluded":true}}

Only tell me whether the website is reachable; don't time it.
{{"request_type":"MONITORING","check_status":true,"measure_speed":false,"speed_excluded":true}}

Compare the newest loading measurement with earlier ones.
{{"request_type":"HISTORY","check_status":false,"measure_speed":false,"speed_excluded":false}}

Write a greeting for my website visitors.
{{"request_type":"UNRELATED","check_status":false,"measure_speed":false,"speed_excluded":false}}

IMPORTANT:
- Historical comparison is not a new measurement.
- Do not measure speed when it is explicitly excluded.
- Mentioning a website does not automatically mean monitoring.
- If either check_status or measure_speed is true,
  request_type must be MONITORING.
- Short, direct monitoring commands must be classified
  as MONITORING.
- Do not classify a new response-time measurement as HISTORY.
- A request for website status alone does not mean STATUS_ONLY.
  STATUS_ONLY requires an explicit exclusion of speed.
- Use UNRELATED only when neither monitoring action
  is requested and the request is not historical.
- Return only the four requested fields.

User request:
{json.dumps(user_request)}
"""

    try:

        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "qwen2.5:0.5b",
                "prompt": prompt,
                "stream": False,
                "format": {
                    "type": "object",
                    "properties": {
                        "request_type": {
                            "type": "string",
                            "enum": [
                                "MONITORING",
                                "HISTORY",
                                "UNRELATED"
                            ]
                        },
                        "check_status": {
                            "type": "boolean"
                        },
                        "measure_speed": {
                            "type": "boolean"
                        },
                        "speed_excluded": {
                            "type": "boolean"
                        }
                    },
                    "required": [
                        "request_type",
                        "check_status",
                        "measure_speed",
                        "speed_excluded"
                    ]
                },
                "options": {
                    "temperature": 0
                }
            },
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        output = json.loads(result["response"])

        if not isinstance(output, dict):
            return "UNKNOWN"

        # Display Qwen's raw structured output for debugging
        print("\nQwen Structured Attributes:")
        print(json.dumps(output, indent=4))

        request_type = output.get("request_type")

        check_status = output.get("check_status")
        measure_speed = output.get("measure_speed")
        speed_excluded = output.get("speed_excluded")

        # Validate Boolean attributes
        if not all(
            type(value) is bool
            for value in [
                check_status,
                measure_speed,
                speed_excluded
            ]
        ):
            return "UNKNOWN"

        # Convert structured attributes into an intent

        # 1. Explicit speed exclusion takes priority
        if speed_excluded:

            if check_status:
                return "STATUS_ONLY"

            return "UNKNOWN"

        # 2. Prioritize explicit measurement attributes
        if measure_speed and check_status:
            return "FULL_CHECK"

        if measure_speed:
            return "SPEED"

        # 3. Check historical intent when no new
        # speed measurement is requested
        if request_type == "HISTORY":
            return "HISTORY"

        # 4. Check status intent
        if check_status:
            return "STATUS"

        # 5. Reject unrelated requests
        if request_type == "UNRELATED":
            return "UNKNOWN"

        return "UNKNOWN"

    except (
        requests.RequestException,
        ValueError,
        KeyError,
        TypeError,
        AttributeError
    ):

        return "UNKNOWN"


if __name__ == "__main__":

    test_requests = [
        "Can visitors open my website?",
        "Check website status",
        "Check website status and response time",
        "Check response time",
        "Check website speed",
        "Check website availability",
        "How long does a page take to appear?",
        "Evaluate availability and loading performance together.",
        "Only tell me whether the website is reachable; don't time it.",
        "Compare the newest loading measurement with earlier ones.",
        "Write a greeting for my website visitors."
    ]

    for request in test_requests:

        intent = detect_intent_with_llm(request)

        print("Request:", request)
        print("Qwen detected:", intent)
        print("-" * 50)
