import mysql.connector

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="trustlens_ai"
)

print("Database Connected Successfully!")