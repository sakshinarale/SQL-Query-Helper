"""Talk to the Ollama model using LangChain."""
import re

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

from config import OLLAMA_MODEL, OLLAMA_URL

SQL_RULES = """You are a MySQL 8 expert.
Database schema:
{schema}

Rules:
- Reply with only the SQL, inside one ```sql block. No explanation.
- Write only what the user asked for. Never add DROP, DELETE or UPDATE on your own.
- You may write any MySQL statement: SELECT, CREATE, INSERT, UPDATE, DELETE,
  ALTER, DROP, views, indexes, CTEs, window functions, procedures, triggers
  and transactions.
- For existing data use only the tables and columns in the schema.
- If the user names another database, write database_name.table_name.
- Do not use DELIMITER.
- "Sales" means SUM(orders.total_amount) when that column exists.
- For "last N days" use: column >= CURDATE() - INTERVAL N DAY."""

TERMS = (
    "sql|dbms|rdbms|database|table|primary key|foreign key|unique key|candidate key|"
    "composite key|key|constraint|data type|clause|operator|function|join|inner join|"
    "left join|right join|self join|cross join|union|subquery|cte|view|index|"
    "window function|case statement|case|normalization|1nf|2nf|3nf|bcnf|"
    "stored procedure|procedure|trigger|transaction|acid|group by|having|where|"
    "ddl|dml|dcl|tcl|dql|schema|query"
)
CONCEPT = re.compile(
    r"^\s*(?:explain\b|define\b|why\b|(?:what(?:'s| is| are)? ?(?:the )?)?difference between\b|"
    r"how (?:do|does|can|to)\b|tell me about\b|what (?:is|are) (?:a |an |the types of |types of )|"
    rf"what (?:is|are) (?:{TERMS})s?(?: in (?:sql|mysql))?\s*\??$)",
    re.IGNORECASE,
)


def is_concept_question(question):
    """True for "What is a primary key?" style questions."""
    return bool(CONCEPT.search(question))


def explain_concept(question):
    return ask_model(
        "You teach SQL to beginners in simple English. Give a short "
        "explanation and one MySQL example.",
        "{question}",
        question=question,
    )


def ask_model(system, user, **values):
    """Send one prompt to the model and return its text reply."""
    prompt = ChatPromptTemplate.from_messages(
        [("system", system), ("human", user)]
    )
    model = ChatOllama(model=OLLAMA_MODEL, base_url=OLLAMA_URL, temperature=0)
    chain = prompt | model | StrOutputParser()
    return chain.invoke(values).strip()


def extract_sql(text):
    """Remove markdown fences or extra words around the SQL."""
    blocks = re.findall(r"```(?:sql|mysql)?[ \t]*\n?(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if blocks:
        return "\n".join(block.strip() for block in blocks)
    start = re.search(
        r"^\s*(SELECT|WITH|INSERT|UPDATE|DELETE|CREATE|ALTER|DROP|TRUNCATE|RENAME|SHOW|"
        r"DESCRIBE|EXPLAIN|USE|GRANT|REVOKE|START|BEGIN|COMMIT|ROLLBACK|SAVEPOINT|CALL|SET)\b",
        text, re.IGNORECASE | re.MULTILINE,
    )
    if start:
        text = text[start.start():]
    return text.strip()


def generate_sql(question, schema_text):
    reply = ask_model(SQL_RULES, "{question}", schema=schema_text, question=question)
    return extract_sql(reply)


def explain_sql(sql, schema_text):
    return ask_model(
        "You teach SQL to beginners. Schema:\n{schema}",
        "Explain this query step by step in simple English:\n{sql}",
        schema=schema_text, sql=sql,
    )


def optimize_sql(sql, schema_text):
    return ask_model(
        "You are a MySQL performance expert. Schema:\n{schema}",
        "Suggest improvements (indexes, rewrite) for this query. "
        "If it is already good, say so:\n{sql}",
        schema=schema_text, sql=sql,
    )


def find_errors(sql, schema_text):
    return ask_model(
        "You are a MySQL expert. Schema:\n{schema}",
        "Find syntax or logic errors in this query and show the corrected "
        "query. If there are none, say so:\n{sql}",
        schema=schema_text, sql=sql,
    )
