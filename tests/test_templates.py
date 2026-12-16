import pytest

from lib import templates


def test_scorecard_valid_verdicts():
    out = templates.scorecard("Dental clinics", 22, "SmileCo, Molar Inc", "fit")
    assert "fit" in out and "22 of 25" in out


def test_scorecard_rejects_bad_verdict():
    with pytest.raises(ValueError):
        templates.scorecard("x", 1, "y", "mostly")


def test_slack_page_ask_shape():
    msg = templates.slack_page_ask("https://x/y")
    assert "https://x/y" in msg
    assert "Select All" in msg
    assert "result count" in msg
    # no scorecard working / internals leak into the page ask
    assert "Segment" not in msg


def test_slack_page_ask_batches_all_urls_in_one_message():
    urls = ["https://x/1", "https://x/2", "https://x/3"]
    msg = templates.slack_page_ask(urls)
    for u in urls:
        assert u in msg
    # one message, not one-per-url: the whole list is present together
    assert msg.count("\n\n") == 1  # instruction block, then the link list


def test_slack_link_wraps_mrkdwn():
    url = "https://app.apollo.io/#/people?organizationIndustryTagIds[]=deadbeef"
    assert templates.slack_link(url, "Page 1") == f"<{url}|Page 1>"


def test_page_ask_emits_mrkdwn_not_bare():
    url = "https://app.apollo.io/#/people?page=1&organizationIndustryTagIds[]=x"
    msg = templates.slack_page_ask([url])
    # the URL appears inside a mrkdwn wrap with a label, never bare
    assert f"<{url}|" in msg
    assert "\n" + url not in msg


def test_page_ask_extracts_page_label_from_url():
    url = "https://app.apollo.io/#/people?page=42&organizationIndustryTagIds[]=x"
    msg = templates.slack_page_ask([url])
    assert f"<{url}|Page 42>" in msg


def test_page_ask_labels_tuples_with_page_number():
    links = [(1, "https://x/p1"), (50, "https://x/p50")]
    msg = templates.slack_page_ask(links)
    assert "<https://x/p1|Page 1>" in msg
    assert "<https://x/p50|Page 50>" in msg


def test_slack_fix_message_shape():
    msg = templates.slack_fix_message("fix table", "https://corrected/x", ["https://x/p1"])
    for token in ("Fix table", "Corrected URL", "Sample pages"):
        assert token in msg
    assert "<https://corrected/x|Corrected URL>" in msg
    assert "<https://x/p1|" in msg


def test_criteria_row_blank_fills():
    row = templates.criteria_row({"id": "S1", "tool": "apollo", "count": "9000"})
    cols = row.split("\t")
    assert len(cols) == len(templates.CRITERIA_SHEET_HEADER)
    assert cols[0] == "S1"
    assert cols[1] == "apollo"


def test_cleanup_checklist_marks_dedupe_manual():
    assert any("manual" in c.lower() for c in templates.CLEANUP_CHECKLIST)
