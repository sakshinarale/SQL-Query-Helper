# SQL Query Helper – AI-Powered Text-to-SQL Generator

Ask a question in English, get the SQL query, the result table and a short summary.

**Tech:** Python, MySQL, Ollama (free local AI), LangChain, Streamlit, Pandas

## Setup (Windows)

1. Install Python 3.10+, MySQL Server 8 + Workbench, and Ollama.
2. `ollama pull qwen2.5-coder:3b`
3. In Workbench (as root) run `database/sample_data.sql` (it recreates ecommerce_db),
   then `database/permissions.sql` once.
4. Double-click `run.bat`.

## Features

English to SQL, concept answers, confirm before changes, database and table
management, results with AI summary, Learn SQL (18 topics), history, library.

## Limits

- The AI can be wrong. Read every query before you confirm it.
- The app user can change only ecommerce_db and databases named practice_*.
- GRANT, REVOKE and user management must be run in Workbench as an administrator.
- A procedure or trigger must be the last statement in a script.
- Chat history is cleared when the page is reloaded.

## Test

    python -m unittest discover tests
