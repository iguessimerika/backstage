from werkzeug.datastructures import MultiDict

from database.links import dbdata_links


def test_map_links_known_fields():
    data = {"instagram": "https://instagram.com/reeka", "audio-1": "https://soundcloud.com/reeka"}
    assert dbdata_links.map_links(data) == [
        (1, "https://instagram.com/reeka"),
        (4, "https://soundcloud.com/reeka"),
    ]


def test_map_links_ignores_unknown_and_empty_fields():
    data = {"ARTISTNAME": "reeka", "instagram": "   ", "youtube": ""}
    assert dbdata_links.map_links(data) == []


def test_map_links_strips_whitespace():
    assert dbdata_links.map_links({"instagram": "  https://instagram.com/x  "}) == [
        (1, "https://instagram.com/x")
    ]


def test_map_links_multiple_additional_links():
    data = MultiDict([
        ("additional_links", "https://a.example"),
        ("additional_links", "https://b.example"),
        ("additional_links_2", "https://c.example"),
    ])
    assert dbdata_links.map_links(data) == [
        (90, "https://a.example"),
        (90, "https://b.example"),
        (90, "https://c.example"),
    ]
