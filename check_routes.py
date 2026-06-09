import sqlite3

conn = sqlite3.connect('database.db')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

cursor.execute('SELECT origin, destination FROM routes')
routes = cursor.fetchall()
print('Available routes:')
for r in routes:
    print(f'  {r["origin"]} -> {r["destination"]}')

conn.close()
