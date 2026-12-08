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
            
def get_events(search=None, location=None, genre_id=None):
    connection = db.get_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)

        sql_select_query = """
            SELECT
                EVENT.EVENTID AS ID,
                EVENT.NAME,
                EVENT.ORGANIZER_ID,
                ORGANIZER.NAME AS ORGANIZER_NAME,
                EVENT.BEGIN_DATE,
                EVENT.END_DATE,
                EVENT.DESCRIPTION,
                EVENT.ADDRESS_ID,
                ADDRESS.CITY AS CITY
            FROM EVENT
            LEFT JOIN ADDRESS ON EVENT.ADDRESS_ID = ADDRESS.ADDRESSID
            LEFT JOIN ORGANIZER ON EVENT.ORGANIZER_ID = ORGANIZER.ORGANIZERID
        """

        # Build WHERE clause only from filters that are set.
        # Values go in as %s parameters (protection against SQL injection).
        conditions = []
        params = []

        # Search field: event name or organizer name
        if search:
            conditions.append("(EVENT.NAME LIKE %s OR ORGANIZER.NAME LIKE %s)")
            search_pattern = f"%{search}%"
            params.extend([search_pattern, search_pattern])

        # Location dropdown
        if location:
            conditions.append("ADDRESS.CITY = %s")
            params.append(location)

        # Genre dropdown: EXISTS avoids duplicate rows for events with several genres
        if genre_id:
            conditions.append("""
                EXISTS (
                    SELECT 1
                    FROM EVENT_GENRE
                    WHERE EVENT_GENRE.EVENT_ID = EVENT.EVENTID
                      AND EVENT_GENRE.GENRE_ID = %s
                )
            """)
            params.append(genre_id)

        if conditions:
            sql_select_query += " WHERE " + " AND ".join(conditions)

        sql_select_query += " ORDER BY EVENT.BEGIN_DATE"

        cursor.execute(sql_select_query, params)
        events = cursor.fetchall()
        return events

    except Exception as e:  # noqa: BLE001
        connection.rollback()
        raise e

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()