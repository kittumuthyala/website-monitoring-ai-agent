def create_plan(intent, url):

    if intent == "STATUS":
        goal = "Check whether the website is reachable."

        steps = [
            {
                "step": 1,
                "task": "Check website HTTP status",
                "tool": "check_status"
            }
        ]

    elif intent == "STATUS_ONLY":
        goal = "Check website availability without measuring speed."

        steps = [
            {
                "step": 1,
                "task": "Check website availability",
                "tool": "check_status"
            }
        ]

    elif intent == "SPEED":
        goal = "Measure website response time."

        steps = [
            {
                "step": 1,
                "task": "Measure response time",
                "tool": "check_response_time"
            }
        ]

    elif intent == "FULL_CHECK":
        goal = "Perform a complete website health check."

        steps = [
            {
                "step": 1,
                "task": "Check website HTTP status",
                "tool": "check_status"
            },
            {
                "step": 2,
                "task": "Measure website response time",
                "tool": "check_response_time"
            }
        ]

    elif intent == "HISTORY":
        goal = "Analyze historical website performance."

        steps = [
            {
                "step": 1,
                "task": "Compare previous response-time measurements",
                "tool": "compare_response_times"
            }
        ]

    else:
        return {
            "goal": "No valid plan available.",
            "intent": intent,
            "url": url,
            "steps": []
        }

    return {
        "goal": goal,
        "intent": intent,
        "url": url,
        "steps": steps
    }