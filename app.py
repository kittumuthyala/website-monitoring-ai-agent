
import io
from contextlib import redirect_stdout

import pandas as pd
import streamlit as st

import main
from database import get_monitoring_history
from logger_config import LOG_FILE


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Website Monitoring AI Agent",
    page_icon="🌐",
    layout="wide"
)


# ==================================================
# SESSION STATE
# ==================================================

if "last_output" not in st.session_state:
    st.session_state.last_output = ""

if "last_url" not in st.session_state:
    st.session_state.last_url = ""

if "run_error" not in st.session_state:
    st.session_state.run_error = None

if "dashboard_url" not in st.session_state:
    st.session_state.dashboard_url = (
        st.session_state.last_url or "https://example.com"
    )


# ==================================================
# MONITORING ACTIONS
# ==================================================

monitoring_actions = {
    "Full website health check":
        "check website status and speed",

    "Check website status":
        "check website status",

    "Measure response time":
        "check response time",

    "Check website availability only":
        "check availability only",

    "Compare today's performance":
        "compare today's speed with previous checks"
}


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def load_history(url, limit=100):

    try:

        history = get_monitoring_history(
            url,
            limit=limit
        )

        return history, None

    except Exception as error:

        return [], str(error)


def get_website_health(record):

    if not record:
        return "NO DATA"

    results = {}

    if record.get("status_code") is not None:

        results["check_status"] = {
            "status_code": record["status_code"]
        }

    if record.get("response_time") is not None:

        results["check_response_time"] = {
            "response_time": record["response_time"]
        }

    return main.generate_health_status(results)


def format_response_time(value):

    if value is None:
        return "Not measured"

    return f"{value:.3f} sec"


def display_response_chart(history):

    valid_records = [
        record
        for record in history
        if (
            isinstance(record.get("response_time"), (int, float))
            and not isinstance(
                record.get("response_time"),
                bool
            )
            and record["response_time"] >= 0
        )
    ]

    # Convert newest-first records into chronological order
    valid_records.reverse()

    if not valid_records:

        st.info(
            "No response-time measurements are available yet."
        )

        return

    chart_data = pd.DataFrame(valid_records)

    chart_data["timestamp"] = pd.to_datetime(
        chart_data["timestamp"],
        errors="coerce"
    )

    chart_data = chart_data.dropna(
        subset=["timestamp"]
    )

    chart_data = chart_data.sort_values(
        "timestamp"
    )

    # Display only the latest 20 valid measurements
    chart_data = chart_data.tail(20)

    chart_data = chart_data.set_index("timestamp")

    st.line_chart(
        chart_data[["response_time"]],
        y_label="Response time (seconds)",
        height=350
    )

    st.caption(
        f"Showing the latest {len(chart_data)} "
        "valid response-time measurements."
    )



def display_history_table(history):

    history_df = pd.DataFrame(history)

    history_df = history_df[
        [
            "id",
            "timestamp",
            "url",
            "status_code",
            "response_time"
        ]
    ]

    history_df = history_df.rename(
        columns={
            "id": "Record ID",
            "timestamp": "Timestamp",
            "url": "Website URL",
            "status_code": "HTTP Status",
            "response_time": "Response Time (seconds)"
        }
    )

    st.dataframe(
        history_df,
        hide_index=True,
        width="stretch"
    )

    return history_df



# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("🌐 Website Monitor")

st.sidebar.caption(
    "AI-powered monitoring dashboard"
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "History",
        "Agent Logs"
    ]
)

st.sidebar.divider()

website_url = st.sidebar.text_input(
    "Website URL",
    key="dashboard_url"
)

st.sidebar.caption(
    "Powered by Qwen 2.5:0.5B and Ollama"
)


# ==================================================
# COMMON DASHBOARD HEADER
# ==================================================

st.title("🌐 Website Monitoring AI Agent")

st.caption(
    "Monitor website availability, measure performance "
    "and analyse historical results."
)

st.divider()


# ==================================================
# PAGE 1: OVERVIEW
# ==================================================

if page == "Overview":

    st.subheader("📊 Website Monitoring Overview")

    # ----------------------------------------------
    # MONITORING ACTION SELECTION
    # ----------------------------------------------

    selected_action = st.selectbox(
        "Select monitoring action",
        list(monitoring_actions.keys()) + ["Custom request"]
    )

    custom_request = ""

    if selected_action == "Custom request":

        custom_request = st.text_input(
            "Enter your custom request",
            placeholder="Example: Is my website responding?"
        )

    # ----------------------------------------------
    # RUN MONITORING BUTTON
    # ----------------------------------------------

    submitted = st.button(
        "🚀 Run AI Monitoring",
        width="stretch"
    )

    if submitted:

        if not website_url.strip():

            st.warning(
                "Please enter a website URL."
            )

        elif not main.validate_url(website_url.strip()):

            st.error(
                "Please enter a valid website URL."
            )

        else:

            # Determine the selected request
            if selected_action == "Custom request":

                user_request = custom_request.strip()

            else:

                user_request = monitoring_actions[
                    selected_action
                ]

            if not user_request:

                st.warning(
                    "Please enter a monitoring request."
                )

            else:

                url = website_url.strip()

                # Get the previous database record
                previous_history, history_error = load_history(
                    url,
                    limit=1
                )

                previous_id = (
                    previous_history[0]["id"]
                    if previous_history
                    else None
                )

                output_buffer = io.StringIO()

                try:

                    with st.spinner(
                        "AI agent is monitoring your website..."
                    ):

                        with redirect_stdout(output_buffer):

                            main.run_agent(
                                user_request,
                                url
                            )

                    st.session_state.last_output = (
                        output_buffer.getvalue()
                    )

                    st.session_state.last_url = url

                    st.session_state.run_error = None

                    # Retrieve updated history
                    updated_history, updated_error = load_history(
                        url,
                        limit=1
                    )

                    latest_record = (
                        updated_history[0]
                        if updated_history
                        else None
                    )

                    # Check whether a new record was saved
                    new_record_saved = (
                        latest_record is not None
                        and latest_record["id"] != previous_id
                    )

                    if new_record_saved:

                        status_code = latest_record["status_code"]

                        response_time = latest_record[
                            "response_time"
                        ]

                        if (
                            status_code is None
                            and response_time is None
                        ):

                            st.error(
                                "Monitoring ran, but no valid "
                                "measurements were collected."
                            )

                        elif (
                            status_code is not None
                            and status_code >= 400
                        ):

                            st.warning(
                                f"Website returned HTTP {status_code}."
                            )

                        elif (
                            status_code is None
                            or response_time is None
                        ):

                            st.info(
                                "Partial monitoring completed. "
                                "One measurement is available."
                            )

                        else:

                            st.success(
                                "Monitoring completed successfully "
                                "and saved to SQLite!"
                            )

                    elif (
                        "HISTORICAL ANALYSIS"
                        in st.session_state.last_output
                    ):

                        st.info(
                            "Historical analysis retrieved. "
                            "No new monitoring measurement was created."
                        )

                    else:

                        st.warning(
                            "No new monitoring record was saved."
                        )

                except Exception as error:

                    st.session_state.last_output = (
                        output_buffer.getvalue()
                    )

                    st.session_state.last_url = url

                    st.session_state.run_error = str(error)

    # ----------------------------------------------
    # DISPLAY EXECUTION ERRORS
    # ----------------------------------------------

    if st.session_state.run_error:

        st.error(
            "Agent execution error: "
            + st.session_state.run_error
        )

    # ----------------------------------------------
    # LOAD WEBSITE HISTORY
    # ----------------------------------------------

    if website_url.strip():

        history, history_error = load_history(
            website_url.strip(),
            limit=100
        )

        if history_error:

            st.error(
                "Could not retrieve monitoring history: "
                + history_error
            )

        elif history:

            latest = history[0]

            status_code = latest["status_code"]

            response_time = latest["response_time"]

            health = get_website_health(latest)

            st.divider()

            # --------------------------------------
            # METRIC CARDS
            # --------------------------------------

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Website Health",
                health,
                border=True
            )

            col2.metric(
                "HTTP Status",
                str(status_code)
                if status_code is not None
                else "Not checked",
                border=True
            )

            col3.metric(
                "Response Time",
                format_response_time(response_time),
                border=True
            )

            col4.metric(
                "Recent Records",
                len(history),
                border=True
            )

            st.caption(
                "Showing up to 100 most recent records."
            )

            st.caption(
                f"Latest measurement: {latest['timestamp']}"
            )

            st.divider()

            # --------------------------------------
            # RESPONSE-TIME CHART
            # --------------------------------------

            st.subheader(
                "📈 Response-Time Performance"
            )

            display_response_chart(history)

        else:

            st.info(
                "No monitoring history found for this website. "
                "Run your first website check to get started."
            )

    # ----------------------------------------------
    # AGENT EXECUTION DETAILS
    # ----------------------------------------------

    if (
        st.session_state.last_output
        and st.session_state.last_url == website_url.strip()
    ):

        st.divider()

        with st.expander(
            "🔍 View Agent Execution Details"
        ):

            st.code(
                st.session_state.last_output,
                language="text"
            )


# ==================================================
# PAGE 2: HISTORY
# ==================================================

elif page == "History":

    st.subheader("🗃️ Monitoring History")

    st.caption(
        "View previous website checks saved in SQLite."
    )

    # Refresh button
    if st.button("🔄 Refresh History"):

        st.rerun()

    if not website_url.strip():

        st.warning(
            "Please enter a website URL in the sidebar."
        )

    elif not main.validate_url(website_url.strip()):

        st.error(
            "Please enter a valid website URL."
        )

    else:

        # Select the number of records
        records_to_show = st.select_slider(
            "Number of records to display",
            options=[10, 20, 30, 50, 100],
            value=50
        )

        history, history_error = load_history(
            website_url.strip(),
            limit=records_to_show
        )

        if history_error:

            st.error(
                "Database retrieval failed: "
                + history_error
            )

        elif history:

            latest = history[0]

            # Calculate average using valid measurements
            valid_times = [
                record["response_time"]
                for record in history
                if (
                    isinstance(
                        record.get("response_time"),
                        (int, float)
                    )
                    and not isinstance(
                        record.get("response_time"),
                        bool
                    )
                    and record["response_time"] >= 0
                )
            ]

            average_time = (
                sum(valid_times) / len(valid_times)
                if valid_times
                else None
            )

            health = get_website_health(latest)

            st.divider()

            # --------------------------------------
            # HISTORY METRIC CARDS
            # --------------------------------------

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Saved Records",
                len(history),
                border=True
            )

            col2.metric(
                "Average Response Time",
                format_response_time(average_time),
                border=True
            )

            col3.metric(
                "Latest Health",
                health,
                border=True
            )

            st.divider()

            # --------------------------------------
            # HISTORICAL CHART
            # --------------------------------------

            st.subheader(
                "📈 Historical Performance"
            )

            display_response_chart(history)

            st.divider()

            # --------------------------------------
            # HISTORY TABLE
            # --------------------------------------

            st.subheader(
                "Recent Monitoring Records"
            )

            history_df = display_history_table(history)

            csv_data = history_df.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                label="⬇️ Download Monitoring History",
                data=csv_data,
                file_name="website_monitoring_history.csv",
                mime="text/csv"
            )

        else:

            st.info(
                "No historical measurements are available "
                "for this website."
            )


# ==================================================
# PAGE 3: AGENT LOGS
# ==================================================

elif page == "Agent Logs":

    st.subheader("📄 Agent Execution Logs")

    st.caption(
        "Review agent execution events, warnings and errors."
    )

    if LOG_FILE.exists():

        log_content = LOG_FILE.read_text(
            encoding="utf-8"
        )

        if log_content.strip():

            st.text_area(
                "Execution Log",
                value=log_content[-20000:],
                height=450,
                disabled=True
            )

            st.download_button(
                "⬇️ Download Agent Logs",
                data=log_content,
                file_name="agent.log",
                mime="text/plain"
            )

        else:

            st.info(
                "The log file is currently empty."
            )

    else:

        st.info(
            "No log file found yet. Run your AI agent "
            "to generate execution logs."
        )


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "Website Monitoring AI Agent | "
    "Python | Qwen 2.5:0.5B | Ollama | "
    "SQLite | Streamlit"
)
