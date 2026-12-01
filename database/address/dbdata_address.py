import db

def create_address(data):
    connection = db.get_connection()
    cursor = None
    try:
        cursor = connection.cursor()

        # Schutz gegen SQL Angriffe
        sql_insert_query = """
            INSERT INTO ADDRESS (STREET, BUILDING_NO, ZIP, CITY, COUNTRY) 
            VALUES (%s, %s, %s, %s, %s)
        """
        insert_tuple = (
            data["street"],
            data["building_no"],
            data["zip"],
            data["city"],
            data["country"]
        )
        
        cursor.execute(sql_insert_query, insert_tuple)
        address_id = cursor.lastrowid
        connection.commit()
        return address_id

    except Exception as e:  # noqa: BLE001
        connection.rollback()
        raise e

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()