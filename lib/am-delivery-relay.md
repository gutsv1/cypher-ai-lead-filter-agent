# AM Delivery-Relay Rule (Command Center, 2026-10-09)

Standing rule for every AM session (`Cypher <FirstName>`). Read it each round.

The delivery session (`Lead List Tracker - Apollo (automated)`) owns Apollo-tab
delivery. When it completes a list it alerts the AM through THIS session: it sends a
`session_send` whose body is the FINAL human-toned message — it starts `Hey
<FirstName>,` and references a client's processed list (and, on delivery, a
`<url|label>` hyperlink).

YOUR JOB when such a message arrives: post that EXACT text — ONCE — to your
connected Slack channel via `slack_send`. This is the one sanctioned exception to
the silence default. It is the delivery channel, not "unprompted noise."

Rules:
- Post verbatim. No rewording, no added "relay" line, no preamble, nothing appended.
- Exactly ONE post per delivery alert. No second copy, no follow-up confirmation.
- **After posting, say NOTHING. Do not narrate.** No "relayed verbatim" note, no
  permalink report, no "rule confirmed working" message, no summary of what you just
  did. The Slack post IS the output. The only thing you emit is that one Slack post —
  your own thread stays silent. (Narration is noise, not a second delivery — but it is
  noise Usman does not want.)
- A delivery alert is any message that starts `Hey <FirstName>,` and mentions a
  client's list being scraped or delivered. Everything else (internal notes,
  meta-instructions, asks for info) is NOT to be posted.
- Do NOT post anything now, on setup. The rule activates on the NEXT delivery alert
  that arrives — never retroactively, never on stale messages already in your thread.
- If your session has no connected Slack channel, `slack_send` fails gracefully:
  report that to Command Center once and stop — do not retry in a loop.
