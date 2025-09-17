import sqlite3

connection = sqlite3.connect('ai_interviewer.db')

with open('schema.sql') as f:
    connection.executescript(f.read())

cur = connection.cursor()

cur.execute("INSERT INTO Candidates (name, email) VALUES (?, ?)",
            ('John Doe', 'john.doe@example.com')
            )

connection.commit()
connection.close()
