import db

def create_address_table():
    connection = None
    cursor = None

    try:
        connection = db.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ADDRESS (
                ADDRESSID INT NOT NULL AUTO_INCREMENT,
                STREET VARCHAR(150) NOT NULL,
                BUILDING_NO VARCHAR(20) NOT NULL, 
                ZIP VARCHAR(10) NOT NULL,
                CITY VARCHAR(100) NOT NULL, 
                COUNTRY VARCHAR(100) NOT NULL DEFAULT 'Deutschland',
                UNIQUE KEY uq_address_id (ADDRESSID)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)

        connection.commit()
        print("Tabelle ADDRESS ist vorhanden oder existiert bereits.")
        return True

    except Exception as error:
        print(f"Tabelle ADDRESS konnte nicht erstellt werden: {error}")
        return False

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()
            

if __name__ == "__main__":
    create_address_table()