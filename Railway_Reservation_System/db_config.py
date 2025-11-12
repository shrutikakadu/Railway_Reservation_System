import mysql.connector

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",          # your MySQL username
        password="ShRuTiKa@2005",  # your MySQL password
        database="railway_db" # your database name
    )
    return connection
