
import sqlite3
import json

from logger_config import logger
from intent_detector import detect_intent
from tools import validate_url, tools
from llm import ask_llm
from analyzer import (
    analyze_results,
    generate_health_status,
    generate_health_summary
)
from database import (
    save_monitoring_result,
    compare_response_times_db,
    compare_todays_response_times_db
)
from intent_llm import detect_intent_with_llm
from intent_validator import validate_intent
from planner import create_plan


def observe_result(tool_name, result):

    if not isinstance(result, dict):
        return {
            "success": False,
            "condition": "TOOL_ERROR",
            "message": "Invalid tool result."
        }

    # Observe website HTTP status
    if tool_name == "check_status":

        status_code = result.get("status_code")

        if (
            type(status_code) is not int
            or not 100 <= status_code <= 599
        ):
            return {
                "success": False,
                "condition": "TOOL_ERROR",
                "message": result.get(
                    "error",
                    "HTTP status code is missing or invalid."
                )
            }

        if 200 <= status_code < 400:
            condition = "RESPONDING"

        elif 400 <= status_code < 500:
            condition = "CLIENT_ERROR"

        elif 500 <= status_code <= 599:
            condition = "SERVER_ERROR"

        else:
            condition = "INFORMATIONAL"

        return {
            "success": True,
            "condition": condition,
            "message": f"Website returned HTTP {status_code}."
        }

    # Observe website response time
    elif tool_name == "check_response_time":

        response_time = result.get("response_time")

        if (
            isinstance(response_time, bool)
            or not isinstance(response_time, (int, float))
            or response_time < 0
        ):
            return {
                "success": False,
                "condition": "TOOL_ERROR",
                "message": result.get(
                    "error",
                    "Response time is missing or invalid."
                )
            }

        if response_time <= 1:
            condition = "FAST"

        elif response_time <= 3:
            condition = "MODERATE"

        else:
            condition = "SLOW"

        return {
            "success": True,
            "condition": condition,
            "message": (
                f"Response time: {response_time} seconds."
            )
        }

    return {
        "success": False,
        "condition": "TOOL_ERROR",
        "message": "Unknown tool."
    }


def decide_next_action(observation, attempt, max_retries=1):

    # Handle tool execution failures
    if not observation.get("success", False):

        if attempt <= max_retries:
            return "RETRY"

        return "FINISH"

    # Examine website conditions
    condition = observation.get("condition")

    if condition in [
        "CLIENT_ERROR",
        "SERVER_ERROR",
        "SLOW"
    ]:
        return "CONTINUE_WITH_WARNING"

    return "CONTINUE"


def execute_plan(plan, url):

    results = {}

    steps = plan["steps"]
    current_step = 0

    print("\n========== AGENT EXECUTION LOOP ==========")

    logger.info("Agent execution loop started")

    # The loop checks the current length of the plan.
    # This allows the agent to append new steps dynamically.
    while current_step < len(steps):

        step = steps[current_step]
        tool_name = step["tool"]

        if tool_name not in tools:

            print("Tool not available:", tool_name)
            print("Agent Decision: FINISH")

            logger.error(
                "Tool not available: %s",
                tool_name
            )

            break

        attempt = 1

        while True:

            print(
                f"\nExecuting Step {step['step']}: "
                f"{step['task']}"
            )

            logger.info(
                "Executing tool: %s | Attempt: %s",
                tool_name,
                attempt
            )

            print("Attempt:", attempt)

            try:
                result = tools[tool_name](url)

            except Exception as error:

                logger.exception(
                    "Tool execution failed: %s",
                    tool_name
                )

                # IMPORTANT:
                # Keep this line INSIDE the except block.
                result = {"error": str(error)}

            # Observe the tool result
            observation = observe_result(
                tool_name,
                result
            )

            print("Observation:", observation["message"])

            print(
                "Observed Condition:",
                observation["condition"]
            )

            # Decide what to do next
            decision = decide_next_action(
                observation,
                attempt
            )

            print("Agent Decision:", decision)

            logger.info(
                "Agent decision: %s | Tool: %s",
                decision,
                tool_name
            )

            # Retry if necessary
            if decision == "RETRY":

                logger.warning(
                    "Retrying tool: %s | Next attempt: %s",
                    tool_name,
                    attempt + 1
                )

                attempt += 1
                continue

            # Store the result
            results[tool_name] = result

            # Handle website or performance warnings
            if decision == "CONTINUE_WITH_WARNING":

                print(
                    "Warning: Agent detected a website "
                    "or performance issue."
                )

                diagnostic_tool = None
                diagnostic_task = None

                condition = observation["condition"]

                logger.warning(
                    "Website issue detected: %s",
                    observation["condition"]
                )

                # If HTTP error occurs, check response time
                if condition in [
                    "CLIENT_ERROR",
                    "SERVER_ERROR"
                ]:

                    if plan.get("intent") == "STATUS_ONLY":

                        print(
                            "Additional speed check skipped "
                            "because the user requested status only."
                        )

                    else:

                        diagnostic_tool = "check_response_time"

                        diagnostic_task = (
                            "Measure response time after HTTP error"
                        )

                # If website is slow, check its status
                elif condition == "SLOW":

                    diagnostic_tool = "check_status"

                    diagnostic_task = (
                        "Verify website status after slow response"
                    )

                # Check whether this tool is already completed
                pending_tools = [
                    pending_step["tool"]
                    for pending_step in steps[current_step + 1:]
                ]

                # Add an additional action only if necessary
                if (
                    diagnostic_tool is not None
                    and diagnostic_tool not in results
                    and diagnostic_tool not in pending_tools
                ):

                    new_step = {
                        "step": len(steps) + 1,
                        "task": diagnostic_task,
                        "tool": diagnostic_tool
                    }

                    steps.append(new_step)

                    print("\nAgent added a diagnostic step:")

                    print(
                        f"Step {new_step['step']}: "
                        f"{new_step['task']}"
                    )

                    logger.info(
                        "Dynamic diagnostic step added: %s",
                        diagnostic_tool
                    )

                else:

                    print(
                        "No additional diagnostic step needed."
                    )

            # Stop if retry failed
            if decision == "FINISH":

                print("Agent stopped after retry failure.")

                logger.error(
                    "Agent stopped after retry failure: %s",
                    tool_name
                )

                return results

            # Continue to the next planned step
            break

        current_step += 1

    print("\n========== EXECUTION COMPLETED ==========")

    logger.info("Agent execution completed")

    return results


def retrieve_history_safely(url, today_only=False):

    try:

        if today_only:
            return compare_todays_response_times_db(url)

        return compare_response_times_db(url)

    except (sqlite3.Error, OSError) as error:

        logger.exception(
            "Historical retrieval failed for: %s",
            url
        )

        print("\nDATABASE RETRIEVAL ERROR:", error)

        return {
            "url": url,
            "measurements": 0,
            "message": (
                "Historical data could not be retrieved "
                "because of a database error."
            ),
            "database_error": True
        }


def save_monitoring_safely(url, results):

    try:

        save_monitoring_result(url, results)

        logger.info(
            "Monitoring results saved to SQLite: %s",
            url
        )

        return True

    except (sqlite3.Error, OSError) as error:

        logger.exception(
            "Database save failed for: %s",
            url
        )

        print("\nDATABASE SAVE ERROR:", error)

        print(
            "Warning: Monitoring completed, "
            "but results could not be saved."
        )

        return False


def generate_final_report(results, url):

    print("\n========== MONITORING REPORT ==========")

    status_result = results.get("check_status")

    if status_result:

        if "error" in status_result:

            print(
                "Website Status:",
                status_result["error"]
            )

        else:

            print(
                "HTTP Status Code:",
                status_result.get("status_code")
            )

            print(
                "Website Message:",
                status_result.get("message")
            )

    time_result = results.get("check_response_time")

    if time_result:

        if "error" in time_result:

            print(
                "Response Time:",
                time_result["error"]
            )

        else:

            print(
                "Response Time:",
                time_result.get("response_time"),
                time_result.get("unit")
            )

    # Analyze monitoring results
    report = analyze_results(results)

    print("\n========== PERFORMANCE ANALYSIS ==========")

    for item in report["analysis"]:
        print("-", item)

    print("\n========== RECOMMENDATIONS ==========")

    for item in report["recommendations"]:
        print("-", item)

    # Website health classification
    print("\n========== WEBSITE HEALTH STATUS ==========")

    health_status = generate_health_status(results)

    print("Website Health:", health_status)

    # Historical performance analysis
    print("\n========== HISTORICAL ANALYSIS ==========")

    history_report = retrieve_history_safely(url)

    if "message" in history_report:

        print(history_report["message"])

    else:

        print(
            "Measurements:",
            history_report["measurements"]
        )

        print(
            "Average Response Time:",
            history_report["average_response_time"],
            "seconds"
        )

        print(
            "First Reading:",
            history_report["first_response_time"]
        )

        print(
            "Latest Reading:",
            history_report["latest_response_time"]
        )

        print("Trend:", history_report["trend"])

        print(
            "Average Comparison:",
            history_report["average_comparison"]
        )

    # Overall website health summary
    print("\n========== OVERALL HEALTH SUMMARY ==========")

    summary = generate_health_summary(results)

    print("Health Status:", summary["health_status"])

    print("\nOverall Message:")
    print(summary["overall_message"])

    print("\nKey Findings:")

    for item in summary["analysis"]:
        print("-", item)

    print("\nRecommended Actions:")

    for item in summary["recommendations"]:
        print("-", item)


def run_agent(user_request, url):

    print("\n========== AI AGENT ==========")
    print("User Request:", user_request)

    logger.info(
        "Agent started | Request: %s | URL: %s",
        user_request,
        url
    )

    # Step 1: Validate URL
    if not validate_url(url):

        print("Invalid website URL.")

        logger.warning(
            "Invalid website URL: %s",
            url
        )

        return

    # Step 2: Ask Qwen to identify intent
    llm_intent = detect_intent_with_llm(user_request)

    print("Qwen Intent:", llm_intent)

    logger.info("Qwen intent: %s", llm_intent)

    # Step 3: Use Python fallback if Qwen returns UNKNOWN
    if llm_intent == "UNKNOWN":

        print(
            "Qwen could not provide a usable intent."
        )

        print("Using Python fallback detection...")

        fallback_intent = detect_intent(user_request)

        print("Fallback Intent:", fallback_intent)

        intent_candidate = fallback_intent

    else:

        intent_candidate = llm_intent

    # Step 4: Validate the predicted intent
    final_intent = validate_intent(
        user_request,
        intent_candidate
    )

    print("Validated Intent:", final_intent)

    logger.info(
        "Validated intent: %s",
        final_intent
    )

    # Step 5: Handle unknown requests
    if final_intent == "UNKNOWN":

        print("Sorry, I couldn't understand your request.")

        logger.warning("Unknown user intent")

        return

    # Step 6: Create an execution plan
    plan = create_plan(final_intent, url)

    print("\n========== AGENT PLAN ==========")
    print("Goal:", plan["goal"])

    for step in plan["steps"]:

        print(
            f"Step {step['step']}: "
            f"{step['task']} "
            f"(Tool: {step['tool']})"
        )

    # Step 7: Handle historical analysis separately
    if final_intent == "HISTORY":

        print("\n========== HISTORICAL ANALYSIS ==========")

        history = retrieve_history_safely(
            url,
            today_only=("today" in user_request.lower())
        )

        print(json.dumps(history, indent=4))

        return

    # Step 8: Execute the agent plan
    results = execute_plan(plan, url)

    # Step 9: Save monitoring results to SQLite
    save_monitoring_safely(url, results)

    # Step 10: Generate final report
    generate_final_report(results, url)


if __name__ == "__main__":

    user_request = input(
        "What should I check about the website? "
    )

    url = input("Enter website URL: ")

    run_agent(user_request, url)
