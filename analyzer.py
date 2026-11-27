def analyze_results(results):

    analysis = []
    recommendations = []

    # Analyze website status
    status_result = results.get("check_status")

    if not status_result:

        analysis.append("Website status could not be verified.")

        recommendations.append(
            "Run a website status check."
        )

    elif "error" in status_result:

        error_message = status_result["error"]

        analysis.append(
            f"Website status check failed: {error_message}"
        )

        recommendations.append(
            "Check the website URL and network connection."
        )

    else:

        status_code = status_result.get("status_code")

        if status_code is None:

            analysis.append(
                "HTTP status code is unavailable."
            )

        elif 200 <= status_code < 400:

            analysis.append(
                "Website is responding successfully."
            )

        elif status_code == 404:

            analysis.append(
                "The requested webpage was not found."
            )

            recommendations.append(
                "Verify the webpage URL and routing."
            )

        elif status_code >= 500:

            analysis.append(
                "The website returned a server error."
            )

            recommendations.append(
                "Investigate the server-side issue."
            )

        else:

            analysis.append(
                f"Website returned HTTP status {status_code}."
            )

            recommendations.append(
                "Investigate the HTTP response."
            )

    # Analyze response time
    time_result = results.get("check_response_time")

    if not time_result:

        analysis.append(
            "Response time information is unavailable."
        )

        recommendations.append(
            "Run a response-time check."
        )

    elif "error" in time_result:

        analysis.append(
            "Response time could not be measured."
        )

        recommendations.append(
            "Check network connectivity and retry the measurement."
        )

    else:

        response_time = time_result.get("response_time")

        if response_time is None:

            analysis.append(
                "Response time information is incomplete."
            )

        elif response_time <= 1:

            analysis.append(
                "Response time is relatively fast."
            )

        elif response_time <= 3:

            analysis.append(
                "Response time is moderate."
            )

        else:

            analysis.append(
                "Response time is relatively high."
            )

            recommendations.append(
                "Investigate website performance and compare "
                "response times across repeated checks."
            )

    if not recommendations:

        recommendations.append(
            "Continue monitoring the website."
        )

    return {
        "analysis": analysis,
        "recommendations": recommendations
    }


def generate_health_status(results):

    status_result = results.get("check_status", {})
    time_result = results.get("check_response_time", {})

    if "error" in status_result:
        return "UNAVAILABLE"

    status_code = status_result.get("status_code")

    if status_code is None:
        return "INCOMPLETE CHECK"

    if status_code >= 400:
        return "NEEDS ATTENTION"

    if "error" in time_result:
        return "INCOMPLETE CHECK"

    response_time = time_result.get("response_time")

    if response_time is None:
        return "INCOMPLETE CHECK"

    if response_time <= 1:
        return "HEALTHY"

    return "PERFORMANCE NEEDS REVIEW"


def generate_health_summary(results):

    health = generate_health_status(results)
    analysis = analyze_results(results)

    summary = {
        "health_status": health,
        "analysis": analysis["analysis"],
        "recommendations": analysis["recommendations"]
    }

    if health == "HEALTHY":
        summary["overall_message"] = (
            "The website is operating normally based "
            "on the current monitoring results."
        )

    elif health == "UNAVAILABLE":
        summary["overall_message"] = (
            "The website could not be reached. "
            "Check its availability and connection."
        )

    elif health == "NEEDS ATTENTION":
        summary["overall_message"] = (
            "The website returned an HTTP error "
            "and requires investigation."
        )

    elif health == "PERFORMANCE NEEDS REVIEW":
        summary["overall_message"] = (
            "The website is responding, but its "
            "response time needs investigation."
        )

    else:
        summary["overall_message"] = (
            "Monitoring information is incomplete. "
            "Run the missing checks again."
        )

    return summary