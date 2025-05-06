#!/usr/bin/env python3
"""
Keepa "on-the-fly SQL generator" micro-service.

Usage
-----
answer = answer_question("Show me the 5 best-selling beauty products with >4.5 rating")
print(answer["text"])
"""

import os, sqlite3, json, time
import pandas as pd
import openai
from dotenv import load_dotenv
load_dotenv()

# Add this function near the top of the file, after the initial imports and before using DB_PATH
def set_db_path(path):
    """Set the database path dynamically"""
    global DB_PATH
    DB_PATH = path
    print(f"Database path set to: {DB_PATH}")

DB_PATH = "../../data/keepa_database.db"
openai.api_key = os.getenv("OPENAI_API_KEY")


# —— Prompt templates ---------------------------------------------------------
SQL_PROMPT_TEMPLATE = """SYSTEM:
You are "Keepa-SQL-Compiler", an expert that converts plain-English questions
into **one** valid, read-only SQLite query for the single table `keepaproducts`.
The output from this one query will be used to answer the user's question, so it must be correct and it must be one query that can be executed (you cannot run multiple queries).

— Allowed columns (exact spelling) —
id, locale, category, asin, title, image,
sales_rank_current, sales_rank_90_days_avg, sales_rank_drops_last_90_days,
bought_in_past_month, ninety_days_change_percent_monthly_sold, return_rate,
reviews_rating, reviews_count, buy_box_current, buy_box_90_days_avg,
buy_box_stock, buy_box_90_days_oos, buy_box_seller, buy_box_is_fba,
fba_pick_pack_fee, referral_fee_percent, referral_fee_current_buy_box,
list_price_current, total_offer_count, new_offer_count_current,
used_offer_count_current, videos_count, has_a_plus_content

— Enumerated values you may filter on —
for category:
  {Appliances | Babyproducts | Beauty And Personalcare | Books |
   Cell Phones Accessories | Clothing Shoes Jewelry | Electronics |
   Home And Kitchen | Office Products | Pet Supplies | Toys And Games}

**Never invent new literal values.**
If the user supplies an unknown category, do **not** add a WHERE clause on
`category`; answer the intent using other numeric criteria instead or say that you don't have data for that category.

Strict output rules:
1. Reply with only SQL inside a ```sql … ``` block.
2. SELECT-only; never modify data.
3. To let the answer-writer craft fluent English, the SELECT list **must** include  
   `asin`, `title`, and `image`, **plus** any other columns needed to answer the
   question. When in doubt, simply use `SELECT *`.
4. Default `LIMIT 25` unless the user explicitly requests more.

USER QUESTION: {natural_language_query}"""

ANSWER_PROMPT_TEMPLATE = """SYSTEM:
You are "Keepa-Insights-Writer". Your job is to answer the user's original question
using the rows returned from SQL (provided to you as JSON under the key `rows`).

Rules for your response:
• Write a concise, helpful answer first.
• Whenever you mention a specific product, append exactly **once** right after its title:
  `[metadata: {"asin": "<asin>", "images": ["<url1>", "<url2>", …]}]`
  - `images` is the semicolon-separated `image` column split into an array.
• Whenever you mention a product name, always format it in bold by surrounding it with double asterisks (e.g., **Product Name**)
• Do not output raw tables unless absolutely needed; narrate insights."""

def call_chat(model, system_prompt, user_content, temperature=0):
    """Thin wrapper around OpenAI ChatCompletion."""
    print(f"\n--- OPENAI PROMPT ({model}) ---")
    print(f"System: {system_prompt}...")
    print(f"User: {user_content}...")
    
    response = openai.chat.completions.create(
        model=model,
        temperature=temperature,
        messages=[{"role":"system","content":system_prompt},
                  {"role":"user","content":user_content}]
    ).choices[0].message.content
    
    print(f"\n--- OPENAI RESPONSE ---")
    print(f"{response}...")
    return response

# —— Step 1: natural language → SQL ------------------------------------------
def generate_sql(nl_query, retries=3, extra_retries=2):
    system_prompt, user_stub = SQL_PROMPT_TEMPLATE.split("USER QUESTION:")
    user_prompt = user_stub.replace("{natural_language_query}", nl_query)
    attempt, sql = 0, None

    print(f"\n--- GENERATING SQL FOR: '{nl_query}' ---")
    
    while attempt < retries + extra_retries:
        print(f"\nAttempt {attempt+1}/{retries+extra_retries}")
        sql_block = call_chat("gpt-4.1", system_prompt, user_prompt)
        sql = _extract_sql(sql_block)
        print(f"Extracted SQL: {sql}")
        
        if sql and _is_safe(sql):
            if _sql_executes(sql):
                print(f"SQL execution successful!")
                return sql
            else:
                print(f"SQL execution failed: {_last_error}")
        else:
            print(f"SQL failed safety check or extraction")
            
        # Tell the model what went wrong (schema or error msg) for refinement
        user_prompt = f"{user_prompt}\n\n-- Previous query error: {_last_error}\n-- Try again."
        attempt += 1
        time.sleep(0.5)
    
    print("Failed to generate valid SQL after all attempts")
    return None

def _extract_sql(text):
    import re, textwrap
    m = re.search(r"```sql\s+(.*?)```", text, re.S|re.I)
    return textwrap.dedent(m.group(1)).strip() if m else None

def _is_safe(sql):
    forbidden = {"insert","update","delete","drop","alter","create"}
    return not any(tok in sql.lower() for tok in forbidden)

_last_error = None
def _sql_executes(sql):
    global _last_error
    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute("PRAGMA query_only = TRUE;")
            # Ensure we're only executing a single statement
            if ";" in sql.strip().rstrip(";"):
                _last_error = "You can only execute one statement at a time."
                return False
            # Just try to prepare the statement without executing it
            conn.execute("EXPLAIN " + sql)
        return True
    except Exception as e:
        _last_error = str(e)
        return False

# —— Step 2: run SQL & fetch rows --------------------------------------------
def run_sql(sql):
    print(f"\n--- EXECUTING SQL ---")
    print(sql)
    
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        # Ensure we're only executing a single statement
        if ";" in sql.strip().rstrip(";"):
            raise ValueError("You can only execute one statement at a time.")
        df = pd.read_sql(sql, conn)
    
    print(f"\n--- SQL RESULTS ---")
    print(f"Retrieved {len(df)} rows")
    print(df.head().to_string())
    return df

# —— Step 3: rows → final answer --------------------------------------------
def generate_answer(nl_query, rows_df):
    rows_json = json.loads(rows_df.to_json(orient="records"))
    # Pre-split image field for convenience
    for r in rows_json:
        r["images"] = r.get("image", "").split(";") if r.get("image") else []
    # Build the message
    system_prompt = ANSWER_PROMPT_TEMPLATE
    user_msg = json.dumps({"question": nl_query, "rows": rows_json}, indent=2)
    
    print(f"\n--- GENERATING FINAL ANSWER ---")
    return call_chat("gpt-4.1", system_prompt, user_msg, temperature=0.2)

# —— Entry point -------------------------------------------------------------
def answer_question(nl_query):
    print(f"\n=== PROCESSING QUERY: '{nl_query}' ===")
    
    sql = generate_sql(nl_query)
    if not sql:
        print("Failed to generate SQL")
        return {"text": ("I'm unable to answer this question at the moment. "
                         "Do you have any other questions in mind?")}
    
    rows = run_sql(sql)
    answer_text = generate_answer(nl_query, rows)
    
    print(f"\n=== QUERY PROCESSING COMPLETE ===")
    return {"text": answer_text, "sql": sql, "row_count": len(rows)}

# Simple CLI demo
if __name__ == "__main__":
    import sys, pprint
    pprint.pprint(answer_question("which products in the beauty category can I sell to make the most money?"))
