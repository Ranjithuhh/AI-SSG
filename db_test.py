
from db import get_connection

con = get_connection()
cur = con.cursor(dictionary=True)

cur.execute("SELECT * FROM events")

events = cur.fetchall()

for event in events:
    print(event)

cur.close()
con.close()
