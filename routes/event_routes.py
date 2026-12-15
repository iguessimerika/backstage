from flask import Blueprint, render_template, request, session, redirect, url_for, abort
from database.artist import dbdata_artist
from database.genre import dbdata_genre
from database.organizer import dbdata_organizer
import db
import event


event_bp = Blueprint("event", __name__)


@event_bp.route("/create_event", methods=["GET", "POST"])
def create_event():
    user_id = session.get("userid")
    if user_id is None:
        return redirect(url_for("index"))

    # Only organizers can create events
    organizer = dbdata_organizer.get_organizer_by_userid(user_id)
    artist_id = dbdata_artist.get_artist_by_userid(user_id)
    
    if organizer is None:
        redirect_url = redirect(url_for("profile_choice"))
        if artist_id is not None:
            redirect_url = redirect(url_for("artist.artist_dashboard"))
        return redirect_url

    errors = {}
    if request.method == "POST":
        form_data = request.form.to_dict()
        errors = event.validate_event(form_data)

        if not errors:
            # Use the organizer from the database, never from the form
            event_id = event.save_event(form_data, organizer["ORGANIZERID"])
            return redirect(url_for("event.event_detail", event_id=event_id))

    return render_template(
        "create_event.html",
        organizer=organizer,
        genres=dbdata_genre.get_genres(),
        errors=errors,
        form=request.form
    )

# Der URL-Converter <int:event_id> akzeptiert nur positive Ganzzahlen;
# bei nicht-numerischen IDs (z. B. /event/abc) gibt Flask automatisch HTTP 404 zurück.
@event_bp.route("/show_event/<int:event_id>", methods=["GET"])
def event_detail(event_id):
    # Ruft die Business-Logik auf und übergibt die Event-ID sowie die User-ID aus der aktuellen Session
    context = event.get_event_details(event_id, session.get("userid"))

    # Wurde kein Datensatz zur ID gefunden, bricht Flask den Request mit einer 404-Fehlerseite ab
    if context is None:
        abort(404)

    # Entpackt das Dictionary (**context) als einzelne Variablen direkt in das Jinja2-Template
    return render_template("show_event.html", **context)