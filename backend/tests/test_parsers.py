import tempfile, os
from app.services.parsers import parse_ltspice_asc, parse_code


def test_ltspice_ground_detection():
    content = "SYMBOL res 0 0 R0 0 0\nSYMBOL voltage 0 0 V1 0 0\nSYMBOL gnd 0 0 0 0 0\n.tran 1ms 10ms\n"
    fd, path = tempfile.mkstemp(suffix=".asc")
    os.write(fd, content.encode())
    os.close(fd)
    r = parse_ltspice_asc(path)
    assert r["has_ground"] is True
    os.remove(path)


def test_code_stats():
    content = "# comment\n\ndef foo():\n    return 1\n# another\n"
    fd, path = tempfile.mkstemp(suffix=".py")
    os.write(fd, content.encode())
    os.close(fd)
    r = parse_code(path)
    assert r["line_count"] >= 4
    assert r["comment_lines"] == 2
    os.remove(path)
