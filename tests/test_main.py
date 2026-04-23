"""Tests for my_project.main module."""

from my_project.main import main


def test_main_runs_without_error(capsys):
    """Test that main() runs without raising an exception."""
    main()
    captured = capsys.readouterr()
    assert "Revenue Summary:" in captured.out
    assert "Enterprise" in captured.out
    assert "SMB" in captured.out
