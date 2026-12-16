"""SQL Query Helper - Streamlit frontend. Run: streamlit run app.py"""
from datetime import datetime
from html import escape

import streamlit as st

import ui
from config import DB_CONFIG, MAX_ROWS, OLLAMA_MODEL, OLLAMA_URL
from database import get_schema, list_databases, schema_as_text
from learn_content import TOPICS
from query_executor import run_query, run_script
from sql_generator import (explain_concept, explain_sql, find_errors, generate_sql,
                           is_concept_question, optimize_sql)
from sql_validator import is_read_only
from summary_generator import summarize

USER_NAME = "Sakshi Narale"
LIBRARY = {
    "Customers": ["Show top 5 customers by sales", "Show total sales by city"],
    "Sales": ["Show total sales from last 40 days", "Show monthly sales"],
    "Products": ["Which products sold the most quantity?", "List all products with price"],
}
TOOLS = {"explain": explain_sql, "optimize": optimize_sql, "errors": find_errors}

st.set_page_config(page_title="SQL Query Helper", page_icon="🗄️", layout="wide")
st.markdown(ui.CSS, unsafe_allow_html=True)

state = st.session_state
state.setdefault("history", [])
state.setdefault("current", None)
state.setdefault("pending", "")

# The database chosen in a dropdown (key "db_choice") is remembered here
state.setdefault("database", DB_CONFIG["database"])
if "db_choice" in state:
    state.database = state.db_choice

databases, schema, links, db_error = [], {}, [], ""
try:
    databases = list_databases()
    if databases and state.database not in databases:
        state.database = databases[0]
        state.pop("db_choice", None)
    schema, links = get_schema(state.database)
except Exception as error:
    db_error = str(error)
schema_text = schema_as_text(state.database, schema, links)


def database_picker(container, **options):
    state.db_choice = state.database
    container.selectbox("Database", databases or [state.database], key="db_choice", **options)


def html(text):
    st.markdown(text, unsafe_allow_html=True)


# ---------- actions ----------
def finish(item):
    """Run the SQL of a chat item. Changes need a confirmation first."""
    if not is_read_only(item["sql"]):
        item["confirm"] = True
        return
    with st.spinner("Running query..."):
        item["df"] = run_query(item["sql"], item["database"])
    try:
        with st.spinner("Writing summary..."):
            item["summary"] = summarize(item["question"], item["df"])
    except Exception as error:
        item["summary"] = f"Summary not available: {error}"


def ask(question="", sql=""):
    """Answer a concept question, or generate SQL (unless given) and handle it."""
    item = {"question": question or "My SQL file", "sql": sql, "df": None, "summary": "",
            "error": "", "notes": "", "confirm": False, "results": None,
            "database": state.database}
    try:
        if not sql and is_concept_question(question):
            with st.spinner("Thinking..."):
                item["notes"] = explain_concept(question)
        else:
            if not sql:
                with st.spinner("Generating SQL..."):
                    item["sql"] = generate_sql(question, schema_text)
            finish(item)
    except Exception as error:
        item["error"] = str(error)
    state.current = item
    state.history.append(item)


def confirm_and_run(item):
    item["confirm"] = False
    try:
        item["results"] = run_script(item["sql"], item["database"])
    except Exception as error:
        item["error"] = str(error)
    st.rerun()  # reload databases and tables


def show_results(results):
    for statement, df, message in results:
        st.caption(statement.splitlines()[0][:100])
        if df is None:
            st.success(message)
        else:
            html(ui.results_table(df))


def run_tool(name):
    item = state.current
    if not item or not item["sql"]:
        st.warning("First generate a SQL query.")
        return
    try:
        with st.spinner("Thinking..."):
            item["notes"] = TOOLS[name](item["sql"], schema_text)
    except Exception as error:
        st.error(str(error))


# ---------- pages ----------
def home_page():
    now = datetime.now()
    greeting = "Good Morning" if now.hour < 12 else "Good Afternoon" if now.hour < 17 else "Good Evening"
    html(f"<div class='greet'>☀️ {greeting}! &nbsp;|&nbsp; {now:%d %b %Y, %I:%M %p}</div>")
    html(f"<div class='hero'>{ui.logo(120)}<div class='title'>Welcome to "
         "<span class='accent'>SQL Query Helper</span></div>"
         "<p>Ask anything about your database, and let AI do the magic ✨</p></div>")
    if db_error:
        st.error(f"Could not connect to MySQL: {db_error}")

    # Question coming from another page (Query Library or History)
    if state.pending:
        question, state.pending = state.pending, ""
        ask(question)

    with st.container(key="askbar"), st.form("ask"):
        box, db, button = st.columns([6, 2, 2], vertical_alignment="center")
        question = box.text_input("Question", placeholder="✨ Show top 5 customers by sales",
                                  label_visibility="collapsed")
        database_picker(db, label_visibility="collapsed")
        if button.form_submit_button("➤ Generate SQL"):
            if question.strip():
                ask(question.strip())
            else:
                st.warning("Please type a question first.")

    with st.container(key="chips"):
        first, second, third, fourth, fifth = st.columns(5)
        if first.button("⚡ Generate SQL"):
            if state.current:
                ask(state.current["question"])
            else:
                st.warning("Type a question above first.")
        if second.button("💡 Explain SQL"):
            run_tool("explain")
        if third.button("📈 Optimize Query"):
            run_tool("optimize")
        if fourth.button("⚠️ Find Errors"):
            run_tool("errors")
        if fifth.button("ℹ️ Database Info"):
            st.switch_page(database_nav)

    current = state.current
    if current:
        show_answer(current)

    with st.container(key="followbar"), st.form("follow", clear_on_submit=True):
        clip, box, button = st.columns([1, 9, 1], vertical_alignment="center")
        with clip.popover("📎"):
            upload = st.file_uploader("Upload a .sql file", type=["sql"])
        more = box.text_input("Next question", placeholder="Ask another question...",
                              label_visibility="collapsed")
        if button.form_submit_button("➤"):
            if upload:
                ask(more.strip(), upload.getvalue().decode("utf-8-sig", errors="replace"))
                st.rerun()
            elif more.strip():
                ask(more.strip())
                st.rerun()


def show_answer(item):
    with st.container(key="answer"):
        html(f"🤖 <b>{escape(item['question'])}</b>")
        if item["sql"]:
            html(f"Here's the SQL query for your question (database: <b>{escape(item['database'])}</b>):")
            st.code(item["sql"], language="sql")
        if item["error"]:
            st.error(item["error"])
        elif item["confirm"]:
            st.warning("⚠️ This query can change or delete data. Read it carefully before running.")
            yes, no, _ = st.columns([2, 1, 4])
            if yes.button("✅ Confirm and Run", key=f"yes{id(item)}"):
                confirm_and_run(item)
            if no.button("Cancel", key=f"no{id(item)}"):
                item["confirm"] = False
                item["error"] = "Cancelled. Nothing was changed."
                st.rerun()
        elif item["results"] is not None:
            html("<div class='ok'>✅ Query Executed Successfully</div>")
            show_results(item["results"])
        elif item["df"] is not None:
            html("<div class='ok'>✅ Query Executed Successfully</div>")
            left, right = st.columns([3, 2])
            with left:
                html("<b>📊 Query Results</b>")
                html(ui.results_table(item["df"]))
            with right:
                html(ui.summary_card(item["summary"]))
        if item["notes"]:
            st.markdown(item["notes"])


def history_page():
    st.title("🕘 Chat History")
    if not state.history:
        st.info("No chats yet. Ask a question on the Home page.")
        return
    for index in range(len(state.history) - 1, -1, -1):
        item = state.history[index]
        with st.container(border=True):
            text, button = st.columns([5, 1], vertical_alignment="center")
            text.markdown(f"**{item['question']}**")
            if item["sql"]:
                text.code(item["sql"], language="sql")
            if button.button("Open", key=f"open{index}"):
                state.current = item
                st.switch_page(home_nav)
    if st.button("🗑️ Clear history"):
        state.history = []
        state.current = None
        st.rerun()


def database_page():
    st.title("🛢️ Database & Tables")
    if db_error:
        st.error(db_error)
    if not databases:
        return
    database_picker(st)

    with st.expander("➕ Create a new database"):
        name = st.text_input("Name (must start with practice_)", placeholder="practice_college")
        if st.button("Create database"):
            if not (name.startswith("practice_") and name.replace("_", "").isalnum() and name.isascii()):
                st.error("Use a name like practice_college (letters, numbers, underscore).")
            else:
                try:
                    run_script(f"CREATE DATABASE `{name}`")
                    state.database = name
                    state.pop("db_choice", None)
                    st.rerun()
                except Exception as error:
                    st.error(f"{error} (Did you run database/permissions.sql?)")

    with st.expander("✍️ SQL Editor (works without AI)"):
        sql = st.text_area("Write SQL", height=180)
        sure = st.checkbox("I have checked this query. It may change data.")
        if st.button("Run SQL") and sql.strip():
            try:
                if is_read_only(sql):
                    html(ui.results_table(run_query(sql, state.database)))
                elif sure:
                    show_results(run_script(sql, state.database))
                    st.info("Open this page again to see updated tables.")
                else:
                    st.warning("Tick the box first, because this query changes data.")
            except Exception as error:
                st.error(str(error))

    st.write(f"Tables in **{state.database}**: {len(schema)}")
    for table, columns in schema.items():
        with st.expander(f"📋 {table}"):
            st.table({"Column": [c for c, _ in columns], "Type": [t for _, t in columns]})
            if st.button("Preview 5 rows", key=f"preview_{table}"):
                try:
                    quoted = table.replace("`", "``")
                    html(ui.results_table(run_query(f"SELECT * FROM `{quoted}` LIMIT 5", state.database)))
                except Exception as error:
                    st.error(str(error))
    if links:
        st.subheader("Relationships")
        for link in links:
            st.write(f"🔗 {link}")


def learn_page():
    st.title("🎓 Learn SQL")
    title = st.selectbox("Topic", list(TOPICS))
    topic = TOPICS[title]
    st.write(topic["about"])
    st.subheader("Example")
    st.code(topic["example"], language="sql")
    st.subheader("Practice")
    for number, task in enumerate(topic["practice"], 1):
        st.write(f"{number}. {task}")
    doubt = st.text_input("Have a doubt? Ask in English", key="doubt")
    if st.button("Ask AI") and doubt.strip():
        try:
            with st.spinner("Thinking..."):
                st.markdown(explain_concept(f"Topic: {title}. {doubt}"))
        except Exception as error:
            st.error(str(error))


def library_page():
    st.title("📚 Query Library")
    st.write("Click a question to run it.")
    for group, questions in LIBRARY.items():
        st.subheader(group)
        for question in questions:
            if st.button(question, key=f"lib_{question}"):
                state.pending = question
                st.switch_page(home_nav)


def settings_page():
    st.title("⚙️ Settings")
    st.subheader("AI Model")
    st.write(f"Model: `{OLLAMA_MODEL}`")
    st.write(f"Ollama address: `{OLLAMA_URL}`")
    st.subheader("Database")
    st.write(f"`{DB_CONFIG['user']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}`")
    st.write(f"Maximum result rows: {MAX_ROWS}")
    st.info("To change these, edit the .env file and restart the app.")
    if st.button("Test database connection"):
        if db_error:
            st.error(db_error)
        else:
            st.success("Connected to MySQL.")


home_nav = st.Page(home_page, title="Home", url_path="home", default=True)
history_nav = st.Page(history_page, title="Chat History", url_path="history")
database_nav = st.Page(database_page, title="Database Info", url_path="database")
library_nav = st.Page(library_page, title="Query Library", url_path="library")
learn_nav = st.Page(learn_page, title="Learn SQL", url_path="learn")
settings_nav = st.Page(settings_page, title="Settings", url_path="settings")
page = st.navigation([home_nav, history_nav, database_nav, library_nav, learn_nav, settings_nav],
                     position="hidden")

# ---------- sidebar ----------
with st.sidebar:
    html(f"<div class='brand'>{ui.logo(80)}<b>SQL Query Helper</b>"
         "<small>AI-Powered Text-to-SQL</small></div>")
    if st.button("💬 ＋ New Chat", key="newchat"):
        state.current = None
        st.switch_page(home_nav)
    st.page_link(history_nav, label="Chat History", icon=":material/history:")
    st.page_link(database_nav, label="Database Info", icon=":material/database:")
    st.page_link(library_nav, label="Query Library", icon=":material/description:")
    st.page_link(learn_nav, label="Learn SQL", icon=":material/school:")
    st.page_link(settings_nav, label="Settings", icon=":material/settings:")
    st.divider()
    badge = "<span class='badge off'>Offline</span>" if db_error else "<span class='badge'>Online</span>"
    html(f"<div class='card'>Connected to {badge}<br><b>🐬 MySQL</b></div>")
    html("<div class='card promo'>📊<br>Turn your questions into SQL<br>with the power of AI ✨</div>")
    html(f"<div class='card'><span class='avatar'>{USER_NAME[0]}</span><b>{USER_NAME}</b></div>")

page.run()
