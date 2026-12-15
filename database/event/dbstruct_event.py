import db


def create_event_table():
    connection = None
    cursor = None

    try:
        connection = db.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS EVENT (
                EVENTID INT NOT NULL AUTO_INCREMENT,
                NAME VARCHAR(50) NOT NULL,
                ORGANIZER_ID INT NOT NULL, 
                BEGIN_DATE DATETIME NOT NULL,
                END_DATE DATETIME NOT NULL, 
                DESCRIPTION VARCHAR(2000) NOT NULL,
                ADDRESS_ID INT NOT NULL,
                STATUS INT NOT NULL DEFAULT 0,
                PRIMARY KEY (EVENTID),
                UNIQUE KEY uq_event_name (NAME)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)

        connection.commit()
        print("Tabelle EVENT ist vorhanden oder existiert bereits.")
        return True

    except Exception as error:
        print(f"Tabelle EVENT konnte nicht erstellt werden: {error}")
        return False

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    create_event_table()