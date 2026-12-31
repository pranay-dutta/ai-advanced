import sqlite3

DB_FILE = "user_preferences.db"

def run_sql(sql, params=()):
    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    result = cur.execute(sql, params).fetchall()
    con.commit() # Commit the changes to the database
    con.close() # Close the connection to the database
    return result

def init_db():
    run_sql("CREATE TABLE IF NOT EXISTS user_preferences(id INTEGER PRIMARY KEY AUTOINCREMENT, fact TEXT UNIQUE)")

def add_fact(fact):
    to_tuple = (fact,)
    run_sql("INSERT OR IGNORE INTO user_preferences(fact) VALUES(?)", to_tuple)

def get_facts():
    return run_sql("SELECT id, fact FROM user_preferences LIMIT 20")

def delete_fact(fact_id):
    to_tuple = (fact_id,)
    run_sql("DELETE FROM user_preferences WHERE id=?", to_tuple)