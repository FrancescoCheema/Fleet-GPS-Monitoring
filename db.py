import sqlite3

try:
    #Connect to SQLite Database and create a cursor
    sqliteConnection = sqlite3.connect('fleet.db')
    cursor = sqliteConnection.cursor()
    print('Database is Initializing..')

    cursor.execute("DROP TABLE IF EXISTS POSITIONS")

    table_creation_query = """
        CREATE TABLE POSITIONS (
         car_id TEXT,
        lat REAL NOT NULL CHECK(lat BETWEEN -90 AND 90),
        lon REAL NOT NULL CHECK(lon BETWEEN -180 AND 180),
        speed REAL NOT NULL CHECK(speed BETWEEN 0 AND 200),
        ts REAL
        );
    """

    index_creation_query = """
        CREATE INDEX idx_positions_car_ts ON positions(car_id, ts);
    """

    cursor.execute(table_creation_query,index_creation_query)
    print("Table is Ready")

finally:
    cursor.close()
    print('SQLite connection closed')