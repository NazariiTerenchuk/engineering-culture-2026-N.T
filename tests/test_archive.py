"""Регресійні тести для `RecentWindow` після інциденту з поділом на нуль."""

from app import archive


def test_recent_window_does_not_fail_after_window_rotation(monkeypatch):
    clock = [0.0]
    monkeypatch.setattr(archive.time, "monotonic", lambda: clock[0])

    window = archive.RecentWindow()
    assert window.observe(2) is None
    assert window.observe(4) is None
    assert window.observe(6) == 3.0

    # Перехід через межу WINDOW_SECONDS (90 с) не повинен викликати ZeroDivisionError.
    clock[0] = 95.0
    assert window.observe(10) is None
    assert window.observe(20) is None
    assert window.observe(30) == 15.0

    # Якщо сама ротація припала на SAMPLE_EVERY-й виклик, порожній буфер повертає None.
    assert window.observe(5) is None
    assert window.observe(7) is None
    clock[0] = 190.0
    assert window.observe(9) is None
