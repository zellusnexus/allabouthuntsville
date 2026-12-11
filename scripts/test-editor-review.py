#!/usr/bin/env python3
"""Regression checks for the review-only queue."""
import runpy
from pathlib import Path
d=runpy.run_path(str(Path(__file__).with_name("editor-review.py")))
events,resources=d["read_records"](d["ROOT"])
go=lambda at:d["queue"](events,resources,d["timestamp"](at))
early=go("2026-12-11T22:00:00Z")
assert any(x["event"]=="Arts Huntsville’s Christkindlmarket" and x["status"]=="Today" for x in early["eventReview"])
assert not any(x["checkDue"] for x in early["eventReview"])
later=go("2026-12-12T19:00:00Z")
assert later["eventCountsOutsideQueue"]["expired"]>=1
assert all(x["checkDue"] for x in later["eventReview"])
market=go("2026-12-18T20:00:00Z")
assert any(x["admissionSource"] for x in market["eventReview"])
future=go("2027-01-12T20:00:00Z")
assert not future["eventReview"]
assert all(x["checkDue"] for x in future["resourceReview"])
assert len({x["url"] for x in early["sourceRegister"]})==len(early["sourceRegister"])
assert all(x["automation"]=="manual review only; no ingestion authorized" for x in early["sourceRegister"])
print("9 editorial queue/source-register assertions passed")
