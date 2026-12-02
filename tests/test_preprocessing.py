from src.preprocessing import clean_text


def test_remove_extra_spaces():
    result = clean_text("Hello     World")
    assert result == "Hello World"


def test_empty_text():
    assert clean_text("") == ""


def test_remove_null_characters():
    result = clean_text("Hello\x00World")
    assert "\x00" not in result


def test_normalize_newlines():
    result = clean_text("Hello\r\nWorld")
    assert "\r" not in result
