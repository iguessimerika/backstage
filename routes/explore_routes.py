from flask import Blueprint, redirect, render_template, request, url_for
from database.address import dbdata_address
from database.event import dbdata_event
from database.explore import dbdata_explore
from database.genre import dbdata_genre


explore_bp = Blueprint("explore", __name__)

@explore_bp.route("/explore", methods=["GET"])
def explore():
    return render_template("explore.html")

@explore_bp.route("/explore/artists-organizers")
def explore_artists_organizers():

    profile_type = request.args.get("profile_type", type=int)
    if profile_type not in (1, 2):
        profile_type = None

    # Filterwerte aus dem Formular (GET-Parameter)
    filters = {
        "name": request.args.get("search", "").strip(),
        "location": request.args.get("location", "").strip(),
        "genres": [g for g in request.args.getlist("genre", type=int) if g],
    }

    profiles = dbdata_explore.get_profiles(profile_type, filters)

    return render_template(
        "explore_artists_organizers.html",
        profiles=profiles,
        profile_type=profile_type,
        filters=filters,
        genres=dbdata_genre.get_genres()
    )
    
@explore_bp.route("/explore/events")
def explore_events():
    search = request.args.get("search")
    location = request.args.get("location")
    genre_id = request.args.get("genre_id", type=int)

    events = dbdata_event.get_events(search=search, location=location, genre_id=genre_id)
    locations = dbdata_address.get_locations()
    genres = dbdata_genre.get_genres()
    print(events)
    return render_template(
        "explore_events.html",
        events=events,
        locations=locations,
        genres=genres
    )