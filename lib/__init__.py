"""Cypher deterministic lib — the mechanised rules from the build spec.

Five spec rules become code here (not prose):
  1. export-cap enforcement      -> capcheck.py
  2. page-depth computation      -> paging.py
  3. headcount band overlap      -> bands.py
  4. URL round-trip              -> roundtrip.py
  5. slack message template      -> templates.py
Tool-specific URL handling lives in apollo_url.py / zoominfo_blob.py.
"""

__all__ = [
    "apollo_url",
    "zoominfo_blob",
    "paging",
    "capcheck",
    "bands",
    "split_advisor",
    "roundtrip",
    "templates",
]
