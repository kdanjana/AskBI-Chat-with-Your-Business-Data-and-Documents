from sqlalchemy import create_engine, text, inspect
from django.conf import settings
from langchain_openai import ChatOpenAI
from decouple import config


# ── Database connection ────────────────────────────────────────
def get_engine():
    db_url = (
        f"postgresql://{config('DB_USER')}:{config('DB_PASSWORD')}"
        f"@{config('DB_HOST')}:{config('DB_PORT')}/{config('DB_NAME')}"
    )
    return create_engine(db_url)


# ── Schema reader ──────────────────────────────────────────────
def get_schema() -> str:
    """
    Reads the business tables from the database and returns
    a human-readable schema description for the LLM.
    """
    engine = get_engine()
    inspector = inspect(engine)

    # Only expose business tables, not Django internal tables
    business_tables = ['customers', 'products', 'orders', 'order_items']

    schema_lines = []
    for table in business_tables:
        try:
            columns = inspector.get_columns(table)
            col_descriptions = ", ".join(
                f"{col['name']} ({col['type']})" for col in columns
            )
            schema_lines.append(f"Table: {table}\nColumns: {col_descriptions}")
        except Exception:
            pass

    return "\n\n".join(schema_lines)


# ── Text to SQL ────────────────────────────────────────────────
def generate_sql(question: str, schema: str) -> str:
    """
    Uses GPT-4o to convert a natural language question
    into a SQL SELECT query.
    """
    llm = ChatOpenAI(
        model="gpt-4o",
        temperature=0,
        openai_api_key=config('OPENAI_API_KEY')
    )

    prompt = f"""You are a SQL expert working with a PostgreSQL database.

Here is the database schema:
{schema}

Write a SQL SELECT query to answer this question:
{question}

Rules:
- Only write SELECT statements
- Never use DROP, DELETE, UPDATE, INSERT, TRUNCATE
- Return only the raw SQL query, no explanation, no markdown, no backticks
- Use proper JOINs when data from multiple tables is needed
- Use aliases for readability
"""

    response = llm.invoke(prompt)
    sql = response.content.strip()

    # Clean up any markdown formatting the LLM might add
    sql = sql.replace("```sql", "").replace("```", "").strip()

    return sql


# ── Safety check ───────────────────────────────────────────────
def is_safe_query(sql: str) -> bool:
    """Block any query that tries to modify or destroy data."""
    dangerous = ['DROP', 'DELETE', 'UPDATE', 'INSERT', 'TRUNCATE', 'ALTER', 'CREATE']
    sql_upper = sql.upper()
    return not any(word in sql_upper for word in dangerous)


# ── Query executor ─────────────────────────────────────────────
def execute_query(sql: str) -> str:
    """
    Runs the SQL query and returns results as formatted text
    for the LLM to reason over.
    """
    if not is_safe_query(sql):
        return "Error: Unsafe query blocked. Only SELECT queries are allowed."

    try:
        engine = get_engine()
        with engine.connect() as conn:
            result = conn.execute(text(sql))
            rows = result.fetchall()
            columns = list(result.keys())

        if not rows:
            return "Query returned no results."

        # Format as readable table
        output = f"Query returned {len(rows)} rows:\n\n"
        output += " | ".join(columns) + "\n"
        output += "-" * 60 + "\n"
        for row in rows[:50]:  # cap at 50 rows
            output += " | ".join(str(v) for v in row) + "\n"

        return output

    except Exception as e:
        return f"Query failed: {str(e)}"


# ── Main SQL Agent function ────────────────────────────────────
def query_database(question: str) -> str:
    """
    Full pipeline:
    1. Read schema
    2. Generate SQL from question
    3. Safety check
    4. Execute and return results
    """
    try:
        schema = get_schema()
        sql    = generate_sql(question, schema)

        print(f"[SQL Agent] Generated SQL:\n{sql}\n")

        result = execute_query(sql)
        return result

    except Exception as e:
        return f"SQL Agent error: {str(e)}"