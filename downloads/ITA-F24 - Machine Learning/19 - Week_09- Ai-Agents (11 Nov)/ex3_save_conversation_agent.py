import lmstudio as lms
import psycopg2

def get_ultra_summary(text):
    """Agent: Summarizes text to be extremely short for database storage."""
    with lms.Client() as client:
        model = client.llm.model()
        
        # System prompt ensures the text is short enough for SQL storage
        prompt = f"Summarize this text in maximum 15 words for a database entry: {text}"
        
        print("[*] AI is shortening the text...")
        result = model.respond(prompt)
        return result.content.strip()

def save_summary_to_sql(topic, summary):
    """Method: Saves the topic and summary into the SQL database."""
    try:
        # Connect to your PostgreSQL database
        conn = psycopg2.connect(
            dbname="your_db",
            user="your_user",
            password="your_password",
            host="localhost"
        )
        cur = conn.cursor()

        # Create table if it doesn't exist
        cur.execute("""
            CREATE TABLE IF NOT EXISTS travel_summaries (
                id SERIAL PRIMARY KEY,
                topic TEXT NOT NULL,
                summary TEXT NOT NULL
            );
        """)

        # Insert the data using parameterized queries
        insert_query = "INSERT INTO travel_summaries (topic, summary) VALUES (%s, %s)"
        cur.execute(insert_query, (topic, summary))
'''
# SQL query including the timestamp column
insert_query = "INSERT INTO travel_summaries (topic, summary, timestamp) VALUES (%s, %s, NOW())"

# Since NOW() is a SQL function, you only need to pass topic and summary as parameters
cur.execute(insert_query, (topic, summary)) '''


        conn.commit()
        cur.close()
        conn.close()
        print(f"Successfully saved topic: {topic}")

    except Exception as e:
        print(f"SQL Error: {e}")

# --- EXECUTION ---
if __name__ == "__main__":
    # Context about Aarhus
    aarhus_info = "Aarhus is Denmark's second-largest city, known for ARoS Art Museum, the Old Town (Den Gamle By), and its vibrant student life."
    topic_name = "Aarhus Highlights"

    # Step 1: Get the short summary
    short_text = get_ultra_summary(aarhus_info)
    
    # Step 2: Save to SQL
    save_summary_to_sql(topic_name, short_text)
