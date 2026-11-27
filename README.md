# Website Monitoring AI Agent

An AI-powered website monitoring application that checks website availability, measures response time, analyzes website health, and tracks historical performance using a local language model.

## Features

- Website availability and HTTP status checking
- Website response-time measurement
- Website health analysis
- Historical monitoring using SQLite
- Response-time comparison and trend analysis
- AI-based user request understanding using Qwen
- Intent validation and tool planning
- Agent execution with observation and decision-making
- Streamlit dashboard for monitoring results
- Agent logs and automated tests

## Technologies Used

- Python
- Ollama
- Qwen 2.5:0.5B
- SQLite
- Streamlit
- Pandas
- Requests
- Unit Testing

## Project Architecture

The application follows an agent-based workflow:

1. Receive a user request
2. Identify the user's intent
3. Validate the detected intent
4. Create an execution plan
5. Select and execute monitoring tools
6. Observe tool results
7. Decide whether to continue, retry, or finish
8. Save monitoring results in SQLite
9. Generate a monitoring report

## Project Structure

```text
Website Monitoring AI Agent/
├── main.py
├── app.py
├── tools.py
├── analyzer.py
├── planner.py
├── intent_detector.py
├── intent_llm.py
├── intent_validator.py
├── database.py
├── logger_config.py
├── test_tools.py
├── test_analyzer.py
├── test_database.py
├── test_execution_loop.py
├── test_agent_workflow.py
├── test_logging.py
├── monitoring.db
└── README.md
```

## Requirements

- Python 3.11
- Ollama
- Qwen 2.5:0.5B model

## Setup and Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd "Website Monitoring AI Agent"
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```cmd
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install and start Ollama

Install Ollama from its official website, then download the model:

```bash
ollama pull qwen2.5:0.5b
```

Make sure Ollama is running before starting the application.

### 5. Run the dashboard

```bash
python -m streamlit run app.py
```

Open the local URL displayed in the terminal.

## Running Tests

Run the project test suite:

```bash
python -m unittest test_database test_execution_loop test_agent_workflow test_logging -v
```

Additional test files can be run individually:

```bash
python -m unittest test_tools -v
python -m unittest test_analyzer -v
```

## Example Use Cases

- Check whether a website is responding
- Measure website response time
- Perform a complete website health check
- Review previous monitoring results
- Compare recent response times
- Identify slow or unavailable websites

## Learning Outcomes

This project demonstrates practical experience with:

- Python application development
- AI-based intent detection
- Tool selection and execution
- Agent planning and execution workflows
- API requests and error handling
- SQLite database integration
- Automated testing
- Streamlit dashboard development

## Limitations

- Monitoring depends on network connectivity and the target website's availability.
- Intent detection may require validation for ambiguous requests.
- Response-time measurements can vary depending on network conditions.
- The application is a learning and portfolio project, not a production monitoring service.

## Author

Krishnapriya Muthyala
B.Tech, Electronics and Computer Engineering  
