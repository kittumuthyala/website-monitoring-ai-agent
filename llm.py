
import requests
import json
import re

from tools import tools


# 1. Correct tool selection using Python

def correct_tool_selection(user_request, selected_tools):

    request = user_request.lower()

    status_keywords = [
        "working",
        "reachable",
        "available",
        "availability",
        "status",
        "accessible",
        "responding",
        "http status",
        "up",
        "down"
    ]

    speed_keywords = [
        "speed",
        "response time",
        "response speed",
        "slow",
        "fast",
        "loading",
        "performance"
    ]

    full_check_keywords = [
        "everything",
        "full check",
        "complete check",
        "overall check"
    ]

    needs_status = any(
        re.search(r"\b" + re.escape(word) + r"\b", request)
        for word in status_keywords
    )

    needs_speed = any(
        re.search(r"\b" + re.escape(word) + r"\b", request)
        for word in speed_keywords
    )

    needs_full_check = any(
        phrase in request
        for phrase in full_check_keywords
    )

    if needs_full_check:
        return ["check_status", "check_response_time"]

    if needs_status or needs_speed:

        final_tools = []

        if needs_status:
            final_tools.append("check_status")

        if needs_speed:
            final_tools.append("check_response_time")

        return final_tools

    return selected_tools


# 2. Ask Ollama to select tools

def ask_llm(user_request):

    prompt = f"""
You are a website monitoring tool selector.

Available tools:

1. check_status:
   Checks whether a website is responding.

2. check_response_time:
   Measures website response speed.

User request:
{user_request}

Select only the necessary tools.

Return JSON in this format:

{{"tools": ["check_status"]}}

Do not provide explanations.
"""

    try:

        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "qwen2.5:0.5b",
                "prompt": prompt,
                "format": {
                    "type": "object",
                    "properties": {
                        "tools": {
                            "type": "array",
                            "items": {
                                "type": "string",
                                "enum": [
                                    "check_status",
                                    "check_response_time"
                                ]
                            }
                        }
                    },
                    "required": ["tools"],
                    "additionalProperties": False
                },
                "stream": False,
                "options": {
                    "temperature": 0
                }
            },
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        print("\nRaw LLM response:", result["response"])

        data = json.loads(result["response"])

        selected_tools = data["tools"]

        if not isinstance(selected_tools, list):
            return []

        # Validate selected tools
        selected_tools = list(dict.fromkeys(
            name for name in selected_tools
            if isinstance(name, str) and name in tools
        ))

        # Correct the selection
        final_tools = correct_tool_selection(
            user_request,
            selected_tools
        )

        return final_tools

    except requests.exceptions.RequestException as error:

        print("Connection error:", error)
        return []

    except (ValueError, KeyError, TypeError) as error:

        print("LLM response error:", error)
        return []
