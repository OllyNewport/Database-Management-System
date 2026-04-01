import psycopg2

try:
    conn = psycopg2.connect(
        dbname="cmps",
        user="postgres",
        password="YOUR_PASSWORD",  
        host="localhost",
        port="5432"
    )

    cur = conn.cursor()

    cur.execute("SELECT * FROM student;")
    rows = cur.fetchall()

    print("Connected! Here are the students:")
    for row in rows:
        print(row)

    cur.close()
    conn.close()

except Exception as e:
    print("Error connecting to the database:", e)
