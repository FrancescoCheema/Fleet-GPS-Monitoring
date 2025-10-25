import sqlite3

try:
    #Connect to SQLite Database and create a cursor
    sqliteConnection = sqlite3.connect('fleet.db')
    cursor = sqliteConnection.cursor()
    print('Database is Initializing..')

    #Create POSITIONS table if it does not exist and defines columns and constraints
    cursor.execute( """
        CREATE TABLE IF NOT EXISTS POSITIONS (
            car_id TEXT,
            lat REAL NOT NULL CHECK(lat BETWEEN -90 AND 90),
            lon REAL NOT NULL CHECK(lon BETWEEN -180 AND 180),
            speed REAL NOT NULL CHECK(speed BETWEEN 0 AND 200),
            ts REAL
        );
    """)

    #Create Index
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_positions_car_ts 
        ON positions(car_id, ts);
    """)

    sqliteConnection.commit()
    print("Table is Ready.")

except Exception as e:
    print(f"Initialization error: {e}")

finally:
    cursor.close()
    print('SQLite connection closed')