import utils


def test_hash_password_is_deterministic():
    assert utils.hash_password("geheim123") == utils.hash_password("geheim123")


def test_hash_password_does_not_return_plain_text():
    assert utils.hash_password("geheim123") != "geheim123"


def test_check_password_correct():
    stored = utils.hash_password("geheim123")
    assert utils.check_password("geheim123", stored) is True


def test_check_password_wrong():
    stored = utils.hash_password("geheim123")
    assert utils.check_password("falsch", stored) is False


def test_format_date():
    # 01.01.2026 12:00 UTC in milliseconds (12:00 so the time zone can't shift the day)
    assert utils.format_date(1767268800000) == "01.01.2026"
