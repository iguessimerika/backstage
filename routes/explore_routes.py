from flask import Blueprint, redirect, render_template, request, url_for

from database.explore import dbdata_explore


explore_bp = Blueprint("explore", __name__)

@explore_bp.route("/explore", methods=["GET"])
def explore():
    return render_template("explore.html")

@explore_bp.route("/explore/artists-organizers")
def explore_artists_organizers():

    profile_type = request.args.get("profile_type", type=int)
    if profile_type not in (1, 2):
        profile_type = None

    profiles = dbdata_explore.get_profiles(profile_type)

    return render_template(
        "explore_artists_organizers.html",
        profiles=profiles,
        profile_type=profile_type
    )