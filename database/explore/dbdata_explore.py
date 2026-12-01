import db


def get_profiles(profile_type=None):
    connection = None
    cursor = None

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
                NULL AS GENRE_NAME,
                2 AS TYPE
            FROM ORGANIZER O
        """

        if profile_type == 1:
            query = artist_select

        elif profile_type == 2:
            query = organizer_select

        else:
            query = artist_select + " UNION ALL " + organizer_select

        query += " ORDER BY NAME, TYPE, ID"

        cursor.execute(query)

        return cursor.fetchall()

    except Exception as error:
        print(f"Profile konnten nicht geladen werden: {error}")
        raise

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()