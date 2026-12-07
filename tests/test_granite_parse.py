from nyra_timing_benchmark.models.granite_speech_adapter import parse_timestamps


def test_parse_silence_and_rollover():
    text = "_ [T:89] we [T:111] are [T:121] _ [T:950] going [T:30] for [T:55]"
    assert parse_timestamps(text) == [
        ("we", 0.89, 1.11),
        ("are", 1.11, 1.21),
        ("going", 9.5, 10.3),
        ("for", 10.3, 10.55),
    ]
