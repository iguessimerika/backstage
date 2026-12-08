import db


def get_profiles(profile_type=None, filters=None):
    connection = None
    cursor = None
    filters = filters or {}

    try:
        connection = db.get_connection()
        cursor = connection.cursor(dictionary=True)

        artist_select = """
            SELECT
                A.ARTISTID AS ID,
                A.ARTISTNAME AS NAME,
                A.LOCATION,
                A.BIO,
                A.GENRE_ID,
                A.SUBGENRE_ID,
                G.VALUE AS GENRE_NAME,
                1 AS TYPE
            FROM ARTIST A
            LEFT JOIN GENRE G
                ON G.GENREID = A.GENRE_ID
        """

        organizer_select = """
            SELECT
                O.ORGANIZERID AS ID,
                O.NAME,
                NULL AS LOCATION,
                NULL AS BIO,
                NULL AS GENRE_ID,
                NULL AS SUBGENRE_ID,
                NULL AS GENRE_NAME,
                2 AS TYPE
            FROM ORGANIZER O
        """

        if profile_type == 1:
            base_query = artist_select

        elif profile_type == 2:
            base_query = organizer_select

        else:
            base_query = artist_select + " UNION ALL " + organizer_select

        # Filter auf das Gesamtergebnis anwenden
        conditions = []
        params = []

        if filters.get("name"):
            conditions.append("P.NAME LIKE %s")
            params.append(f"%{filters['name']}%")

        if filters.get("location"):
            conditions.append("P.LOCATION LIKE %s")
            params.append(f"%{filters['location']}%")

        # Gesuchtes Genre kann Haupt- oder Subgenre des Künstlers sein
        if filters.get("genres"):
            placeholders = ", ".join(["%s"] * len(filters["genres"]))
            conditions.append(
                f"(P.GENRE_ID IN ({placeholders})"
                f" OR P.SUBGENRE_ID IN ({placeholders}))"
            )
            params.extend(filters["genres"])
            params.extend(filters["genres"])

        query = f"SELECT * FROM ({base_query}) AS P"

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY P.NAME, P.TYPE, P.ID"

        cursor.execute(query, params)

        return cursor.fetchall()

    except Exception as error:
        print(f"Profile konnten nicht geladen werden: {error}")
        raise

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()
