import pytest

import artist

FULL_ARTIST = {
    "ARTISTNAME": "reeka",
    "PICTURE": b"img",
    "LOCATION": "Berlin",
    "BIO": "Hi!",
    "GENRE_ID": 3,
    "links": [{"VALUE": "https://soundcloud.com/reeka/try"}],
}


def test_empty_profile_is_zero_percent():
    completion, next_step = artist.get_profile_progress({})
    assert completion == 0
    assert "Künstlernamen" in next_step


def test_full_profile_is_hundred_percent_without_hint():
    completion, next_step = artist.get_profile_progress(FULL_ARTIST)
    assert completion == 100
    assert next_step is None


def test_next_step_is_first_missing_field():
    data = dict(FULL_ARTIST, PICTURE=None, BIO="")
    completion, next_step = artist.get_profile_progress(data)
    assert completion == 67  # 4 of 6
    assert "Profilbild" in next_step  # PICTURE comes before BIO


@pytest.mark.parametrize("url", [
    "https://soundcloud.com/x/y",
    "https://open.spotify.com/track/123",
    "https://x.bandcamp.com/track/y",
    "https://example.com/demo.MP3",
])
def test_audio_link_detected(url):
    assert artist.has_audio_link({"links": [{"VALUE": url}]}) is True


@pytest.mark.parametrize("links", [None, [], [{"VALUE": "https://instagram.com/reeka"}]])
def test_no_audio_link(links):
    assert artist.has_audio_link({"links": links}) is False
