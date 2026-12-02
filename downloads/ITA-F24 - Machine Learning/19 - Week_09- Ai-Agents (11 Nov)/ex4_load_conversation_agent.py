import psycopg2
from datetime import datetime

def check_for_previous_knowledge(topic):
    """
    Checks the database for the most recent similar topic and 
    returns a formatted answer for the user.
    """
    try:
        # Connection to your PostgreSQL database
        conn = psycopg2.connect(
            dbname="your_db",
            user="your_user",
            password="your_password",
            host="localhost"
        )
        cur = conn.cursor()

        # SQL Query:
        # We use ILIKE for case-insensitive matching.
        # We order by timestamp DESC to get the most recent entry first.
        query = """
            SELECT topic, summary, timestamp 
            FROM travel_summaries 
            WHERE topic ILIKE %s 
            ORDER BY timestamp DESC 
            LIMIT 1;
        """
        
        # Search for the topic with wildcards (e.g., 'Aarhus' matches 'Aarhus Trip')
        cur.execute(query, (f'%{topic}%',))
        record = cur.fetchone()

        cur.close()
        conn.close()

        if record:
            topic_name, summary, stored_time = record
            
            # Format the timestamp for a friendly user message
            friendly_time = stored_time.strftime("%B %d, %Y at %H:%M")
            
            # Construct the final answer
            response = f"I recall we discussed '{topic_name}' before. " \
                       f"On {friendly_time}, I saved this summary: '{summary}'."
            return response
        else:
            return f"I have no prior records regarding '{topic}建筑'."

    except Exception as e:
        return f"An error occurred while checking the history: {e}"

# --- EXAMPLE USAGE ---
user_query = "Aarhus"
history_response = check_for_previous_knowledge(user_query)

print("-" * 30)
print(history_response)
print("-" * 30)
