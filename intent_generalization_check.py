
from intent_llm import detect_intent_with_llm
from intent_validator import validate_intent
from intent_detector import detect_intent


test_requests = [
    (
        "Can visitors open my website?",
        "STATUS"
    ),
    (
        "How long does a page take to appear?",
        "SPEED"
    ),
    (
        "Evaluate availability and loading performance together.",
        "FULL_CHECK"
    ),
    (
        "Only tell me whether the website is reachable; don't time it.",
        "STATUS_ONLY"
    ),
    (
        "Compare the newest loading measurement with earlier ones.",
        "HISTORY"
    ),
    (
        "Write a greeting for my website visitors.",
        "UNKNOWN"
    )
]


def run_generalization_tests():

    print("\n========== NATURAL LANGUAGE TESTING ==========")

    for request, expected_intent in test_requests:

        print("\nUser Request:", request)

        # Ask Qwen to identify the intent
        qwen_intent = detect_intent_with_llm(request)

        # Check existing Python phrase detection
        keyword_intent = detect_intent(request)

        # Validate the Qwen prediction
        final_intent = validate_intent(
            request,
            qwen_intent
        )

        print("Expected Intent:", expected_intent)
        print("Qwen Intent:", qwen_intent)
        print("Keyword Detection:", keyword_intent)
        print("Final Validated Intent:", final_intent)

        if final_intent == expected_intent:
            print("Result: CORRECT")
        else:
            print("Result: NEEDS IMPROVEMENT")


if __name__ == "__main__":
    run_generalization_tests()
