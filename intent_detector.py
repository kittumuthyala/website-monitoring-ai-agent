def detect_intent(user_request):

    request = user_request.lower().strip()

    # Check whether the user wants historical analysis
    if any(word in request for word in [
        "getting slower",
        "slowing down",
        "performance trend",
        "historical",
        "history"
    ]):
        return "HISTORY"

    # Check whether the user wants status only
    if any(phrase in request for phrase in [
        "only the status",
        "status only",
        "not speed",
        "without response time"
    ]):
        return "STATUS_ONLY"

    # Check whether the user wants a complete check
    if any(phrase in request for phrase in [
        "everything",
        "full check",
        "complete check"
    ]):
        return "FULL_CHECK"

    # Check whether the user wants response speed
    if any(phrase in request for phrase in [
        "how quickly",
        "response time",
        "loading speed",
        "response speed",
        "how fast"
    ]):
        return "SPEED"

    # Check whether the user wants website status
    if any(phrase in request for phrase in [
        "working",
        "reachable",
        "website status",
        "available",
        "is my website up"
    ]):
        return "STATUS"

    return "UNKNOWN"


if __name__ == "__main__":

    requests_to_test = [
        "Is my website working?",
        "Is my website reachable?",
        "How quickly does my website respond?",
        "Check my website loading speed.",
        "Check everything about my website.",
        "Check only the status, not speed.",
        "Is my website getting slower?",
        "Can visitors access my website?",
        "Tell me if my website is responding.",
        "Measure the time taken by my website.",
        "Give me a complete website health check.",
        "Compare today's speed with previous checks.",
        "Don't measure speed, just see if it is online."
    ]

    for request in requests_to_test:
        intent = detect_intent(request)

        print("Request:", request)
        print("Detected intent:", intent)
        print("-" * 40)