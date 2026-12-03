# -*- coding: utf-8 -*-
"""Нормализация выводов программ (CRLF -> LF) и запись в test_output."""
from pathlib import Path

root = Path(__file__).resolve().parent.parent
for src, dst in [("_new_main.out", "static_main.out"), ("_new_bad.out", "static_bad.out")]:
    data = (root / src).read_bytes().replace(b"\r\n", b"\n")
    (root / "test_output" / dst).write_bytes(data)
    print(dst, len(data))
