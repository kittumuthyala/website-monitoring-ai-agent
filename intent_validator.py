def validate_intent(user_request, llm_intent):

    request = user_request.lower().strip()


    # Detect explicit requests to exclude speed measurement
    speed_exclusion_phrases = [
        "don't time it",
        "do not time it",
        "don't measure speed",
        "do not measure speed",
        "without measuring speed",
        "without timing"
    ]

    status_context_phrases = [
        "reachable",
        "online",
        "availability",
        "available",
        "accessible",
        "responding",
        "website status",
        "site status"
    ]

    has_speed_exclusion = any(
        phrase in request
        for phrase in speed_exclusion_phrases
    )

    has_status_context = any(
        phrase in request
        for phrase in status_context_phrases
    )

    if has_speed_exclusion and has_status_context:
        return "STATUS_ONLY"
 

    # Detect requests asking for both status and speed
    status_indicators = [
       "status",
       "working",
       "online",
       "reachable",
       "available",
       "responding"
     ]

    speed_indicators = [
       "speed",
       "response time",
       "loading time",
       "performance"
    ]

    has_status = any(
    word in request for word in status_indicators
    )

    has_speed = any(
    word in request for word in speed_indicators
    )

    if has_status and has_speed:
        return "FULL_CHECK"

    # 1. Historical analysis
    history_phrases = [
        "previous checks",
        "previous measurements",
        "historical",
        "getting slower",
        "performance trend",
        "compare today's speed",
        "performance over time"
    ]

    if any(p in request for p in history_phrases):
        return "HISTORY"

    # 2. Status only
    status_only_phrases = [
        "don't measure speed",
        "do not measure speed",
        "not speed",
        "only status",
        "just see if it is online",
        "without response time",
        "availability only"
    ]

    if any(p in request for p in status_only_phrases):
        return "STATUS_ONLY"

    # 3. Complete check
    full_check_phrases = [
        "complete website health check",
        "check everything",
        "full website check",
        "full diagnostic"
    ]

    if any(p in request for p in full_check_phrases):
        return "FULL_CHECK"

    # 4. Website status
    status_phrases = [
        "can visitors access",
        "website is responding",
        "is my website working",
        "is my website reachable",
        "site online",
        "customers open",
        "website online"
    ]

    if any(p in request for p in status_phrases):
        return "STATUS"

    # 5. Response speed
    speed_phrases = [
        "measure the time",
        "response time",
        "loading speed",
        "how quickly",
        "how fast",
        "how long does this page take to load"
    ]

    if any(p in request for p in speed_phrases):
        return "SPEED"

    # 6. Use validated LLM prediction as fallback
    allowed_intents = {
        "STATUS",
        "SPEED",
        "FULL_CHECK",
        "STATUS_ONLY",
        "HISTORY",
        "UNKNOWN"
    }

    if llm_intent in allowed_intents:
        return llm_intent

    return "UNKNOWN"

if __name__ == "__main__":

    test_cases = [
    ("Is the site online?", "UNKNOWN"),
    ("Can customers open this website?", "UNKNOWN"),
    ("How long does this page take to load?", "UNKNOWN"),
    ("Review my website's performance over time.", "UNKNOWN"),
    ("Run a full diagnostic on my website.", "UNKNOWN"),
    ("Check availability only.", "UNKNOWN")
    ]

    for request, llm_intent in test_cases:

        final_intent = validate_intent(request, llm_intent)

        print("Request:", request)
        print("Qwen prediction:", llm_intent)
        print("Validated intent:", final_intent)
        print("-" * 50)