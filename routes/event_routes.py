from flask import Blueprint, render_template, request, session, redirect, url_for
from database.genre import dbdata_genre
import db
import event


event_bp = Blueprint("event", __name__)


@event_bp.route("/create_event", methods=["GET", "POST"])
def create_event():
    user_id = session.get("userid")
    if user_id is None:
        return redirect(url_for("index"))

    # Only organizers can create events
    #organizer = dbdata_organizer.get_organizer_by_userid(user_id)
    organizer = get_organizer_id(user_id)  # add get organizer_id function when implemented
    
    if organizer is None:
        return redirect(url_for("profile_choice"))

    if request.method == "POST":
        # Use the organizer from the database, never from the form
        organizer_id = organizer["ORGANIZERID"]
        event.save_event(request.form.to_dict(), organizer_id)
        
        
        

    return render_template(
        "create_event.html",
        organizer=organizer,
        genres=dbdata_genre.get_genres()
    )


# temporary function for getting the organizer id
def get_organizer_id(user_id):
    connection = db.get_connection()
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT ORGANIZERID, NAME FROM ORGANIZER WHERE USER_ID = %s",
            (user_id,),
        )
        return cursor.fetchone()  # dict or None if the user has no organizer profile

    finally:
        if cursor is not None:
            cursor.close()
            connection.close()