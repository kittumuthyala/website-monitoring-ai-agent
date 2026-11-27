test_cases = [
    {
        "request": "Is my website working?",
        "expected_intent": "STATUS"
    },
    {
        "request": "Is my website reachable?",
        "expected_intent": "STATUS"
    },
    {
        "request": "How quickly does my website respond?",
        "expected_intent": "SPEED"
    },
    {
        "request": "Check my website loading speed.",
        "expected_intent": "SPEED"
    },
    {
        "request": "Check everything about my website.",
        "expected_intent": "FULL_CHECK"
    },
    {
        "request": "Check only the status, not speed.",
        "expected_intent": "STATUS_ONLY"
    },
    {
        "request": "Is my website getting slower?",
        "expected_intent": "HISTORY"
    }
]

for test in test_cases:
    print("Request:", test["request"])
    print("Expected intent:", test["expected_intent"])
    print("-" * 50)