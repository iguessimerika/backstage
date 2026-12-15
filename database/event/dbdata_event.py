from urllib.parse import quote
from keywords import event_status, event_status_colors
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
        raise 

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

def get_event_details(event_id, current_user_id=None):
    connection = db.get_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)

        # 1. Event + Veranstalter laden
        cursor.execute(
            """
            SELECT e.*, o.NAME AS ORGANIZER_NAME
            FROM EVENT e
            LEFT JOIN ORGANIZER o ON e.ORGANIZER_ID = o.ORGANIZERID
            WHERE e.EVENTID = %s
            """,
            (event_id,),
        )
        row = cursor.fetchone()
        if row is None:
            return None

        organizer = {
            "ORGANIZERID": row["ORGANIZER_ID"],
            "NAME": row["ORGANIZER_NAME"],
        }

        # 2. Optional: Adresse laden & Karten-URL bauen
        address = None
        map_embed_url = None
        if row.get("ADDRESS_ID"):
            cursor.execute(
                "SELECT * FROM ADDRESS WHERE ADDRESSID = %s",
                (row["ADDRESS_ID"],),
            )
            address = cursor.fetchone()

            if address:
                address_parts = [
                    f"{address.get('STREET', '')} {address.get('BUILDING_NO', '')}".strip(),
                    f"{address.get('ZIP', '')} {address.get('CITY', '')}".strip(),
                    address.get("COUNTRY", ""),
                ]
                query = ", ".join(part for part in address_parts if part)
                if query:
                    map_embed_url = f"https://maps.google.com/maps?q={quote(query)}&t=&z=15&ie=UTF8&iwloc=&output=embed"

        # 3. Optional: Zugeordnete Genres laden
        cursor.execute(
            """
            SELECT g.GENREID, g.VALUE
            FROM GENRE g
            INNER JOIN EVENT_GENRE eg ON g.GENREID = eg.GENRE_ID
            WHERE eg.EVENT_ID = %s
            ORDER BY g.VALUE ASC
            """,
            (event_id,),
        )
        genres = cursor.fetchall()

        # 4. Prüfen, ob der eingeloggte Nutzer der Ersteller (Veranstalter) ist
        is_owner = False
        if current_user_id is not None:
            cursor.execute(
                "SELECT ORGANIZERID FROM ORGANIZER WHERE USER_ID = %s",
                (current_user_id,),
            )
            current_organizer = cursor.fetchone()
            if current_organizer and current_organizer["ORGANIZERID"] == row["ORGANIZER_ID"]:
                is_owner = True

        return {
            "event": row,
            "organizer": organizer,
            "address": address,
            "genres": genres,
            "event_status": event_status(),
            "event_status_colors": event_status_colors(),
            "is_owner": is_owner,
            "map_embed_url": map_embed_url,
        }
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()
        
def event_name_exists(name):
    connection = db.get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT 1 FROM EVENT WHERE NAME = %s LIMIT 1",
            (name,),
        )
        return cursor.fetchone() is not None

    finally:
        if cursor is not None:
            cursor.close()
        connection.close()