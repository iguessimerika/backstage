import db


def create_event(data):
    connection = db.get_connection()
    cursor = None
    try:
        cursor = connection.cursor()

        # Schutz gegen SQL Angriffe
        sql_insert_query = """
            INSERT INTO EVENT (NAME, ORGANIZER_ID, BEGIN_DATE, END_DATE, DESCRIPTION, ADDRESS_ID) 
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        insert_tuple = (
            data["name"],
            data["organizer_id"],
            data["begin_date"],
            data["end_date"],
            data["description"],
            data["address_id"]
        )
        cursor.execute(sql_insert_query, insert_tuple)
        event_id = cursor.lastrowid
        connection.commit()
        return event_id

    except Exception as e:  # noqa: BLE001
        connection.rollback()
        raise e

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()