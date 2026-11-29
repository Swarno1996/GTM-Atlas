"""Behaviour of the Code nodes, run outside n8n with tests/harness.js."""
import json
from datetime import datetime, timedelta, timezone

import pytest

NOW = "2026-11-30T09:00:00Z"


def days_ago(n):
    return (datetime(2026, 11, 30, tzinfo=timezone.utc) - timedelta(days=n)).date().isoformat()


# ---- GTM-02 scoring
def cfg02(built):
    wf = built["gtm-02-score-accounts"]
    c = next(n for n in wf["nodes"] if n["name"] == "Config")
    vals = {a["name"]: a["value"] for a in c["parameters"]["assignments"]["assignments"]}
    vals["now"] = NOW
    return vals


def test_fit_alone_cannot_reach_tier_a(code, built):
    acct = {"domain": "a.example", "industry": "Logistics", "employees": 1500, "country": "DE", "signals": []}
    out = code.run("gtm-02", "Score and tier", [{}], {"Config": [cfg02(built)], "Start": [acct]})
    assert out[0]["tier"] == "B" and out[0]["fit_score"] == 100


def test_fresh_signal_lifts_to_a_and_old_signal_decays(code, built):
    fresh = {"domain": "f.example", "industry": "logistics", "employees": 1500, "country": "DE",
             "signals": [{"type": "new_sales_leader", "date": days_ago(5), "note": "new CRO"}, {"type": "hiring_sales", "date": days_ago(10)}]}
    stale = dict(fresh, domain="s.example", signals=[{"type": "new_sales_leader", "date": days_ago(170)}])
    expired = dict(fresh, domain="e.example", signals=[{"type": "new_sales_leader", "date": days_ago(200)}])
    out = {o["domain"]: o for o in code.run("gtm-02", "Score and tier", [{}], {"Config": [cfg02(built)], "Start": [stale, fresh, expired]})}
    assert out["f.example"]["tier"] == "A" and out["f.example"]["top_signal"]["type"] == "new_sales_leader"
    assert out["s.example"]["signal_score"] < 5 and out["e.example"]["signal_score"] == 0


def test_hard_filter_excludes(code, built):
    out = code.run("gtm-02", "Score and tier", [{}],
                   {"Config": [cfg02(built)], "Start": [{"domain": "x.example", "industry": "logistics", "employees": 50, "country": "FR"}]})
    assert out[0]["tier"] == "X" and out[0]["excluded"]


# ---- GTM-03 waterfall
START = {"first_name": "Lena", "last_name": "Hartmann", "domain": "hansa.example", "need_phone": False}


def test_waterfall_accepts_hunter_email(code):
    out = code.run("gtm-03", "Normalize Hunter", [{"data": {"email": "Lena.Hartmann@hansa.example", "score": 92}}], {"Start": [START]})
    assert out[0]["found"] and out[0]["email"] == "lena.hartmann@hansa.example" and out[0]["email_source"] == "hunter"


def test_waterfall_falls_through_on_error_and_keeps_attempts(code):
    first = code.run("gtm-03", "Normalize Hunter", [{"error": {"message": "429 Too Many Requests"}}], {"Start": [START]})[0]
    assert first["found"] is False and first["attempts"][0]["error"].startswith("429")
    second = code.run("gtm-03", "Normalize Prospeo", [{"person": {"email": {"email": "lena@hansa.example", "status": "VERIFIED", "revealed": True}}}],
                      {"Normalize Hunter": [first]})[0]
    assert second["found"] and second["email_source"] == "prospeo" and len(second["attempts"]) == 2


def test_waterfall_needs_phone_for_call_lists(code):
    s = dict(START, need_phone=True)
    out = code.run("gtm-03", "Normalize Hunter", [{"data": {"email": "lena@hansa.example"}}], {"Start": [s]})[0]
    assert out["found"] is False and out["email"]
    lusha = {"contact": {"data": {"phoneNumbers": [{"number": "+49 40 9999 0000", "doNotCall": True}, {"number": "+49 40 1234 5678", "doNotCall": False}]}}}
    out2 = code.run("gtm-03", "Normalize Lusha", [lusha], {"Normalize Prospeo": [out]})[0]
    assert out2["found"] and out2["phone"] == "+494012345678" and out2["phone_source"] == "lusha"


def test_waterfall_ignores_masked_values(code):
    masked = {"person": {"email": {"email": "lena.*****@hansa.example", "status": "VERIFIED", "revealed": True}, "mobile": {"mobile": "+49 1**", "revealed": False}}}
    out = code.run("gtm-03", "Normalize Prospeo", [masked], {"Normalize Hunter": [dict(START, attempts=[])]})[0]
    assert out["found"] is False and out["email"] is None and out["phone"] is None


def test_finalize_drops_unverified_and_invalid(code):
    cfg = {"accept_catch_all": "false", "require_verification": "true"}
    c = {"email": "lena@hansa.example", "phone": None}
    assert code.run("gtm-03", "Finalize", [{"result": "invalid"}], {"Collect result": [c], "Config": [cfg]})[0]["email"] is None
    assert code.run("gtm-03", "Finalize", [{"result": "valid"}], {"Collect result": [c], "Config": [cfg]})[0]["email"] == c["email"]
    assert code.run("gtm-03", "Finalize", [{"result": "catchall"}], {"Collect result": [c], "Config": [cfg]})[0]["outcome"] == "not_found"


# ---- GTM-04 CRM guard
def plan(code, start, companies=(), contacts=(), supp=()):
    return code.run("gtm-04", "Plan writes", [{}], {"Start": [start], "Search company by domain": [{"results": list(companies)}],
                                                   "Search contact by email": [{"results": list(contacts)}], "Check suppression": list(supp) or [{}]})[0]


LEAD = {"mode": "outbound", "company": {"name": "Hansa", "domain": "https://www.Hansa.example/about"}, "contact": {"email": "Lena@Hansa.example"}}


def test_crm_new_company_and_contact(code):
    p = plan(code, LEAD)
    assert p["action"] == "write" and p["create_company"] and p["domain"] == "hansa.example" and p["email"] == "lena@hansa.example"


def test_crm_skips_customer_for_outbound_but_not_inbound(code):
    co = {"id": "c1", "properties": {"lifecyclestage": "customer", "hubspot_owner_id": "77"}}
    assert plan(code, LEAD, [co])["reason"] == "customer_or_open_deal"
    p = plan(code, dict(LEAD, mode="inbound"), [co])
    assert p["action"] == "write" and p["owner_id"] == "77" and p["create_company"] is False


def test_crm_suppression_by_domain_email_or_contact_id(code):
    assert plan(code, LEAD, supp=[{"key": "hansa.example", "kind": "opt_out"}])["reason"] == "suppressed_opt_out"
    ct = {"id": "9", "properties": {}}
    assert plan(code, LEAD, contacts=[ct], supp=[{"key": "hubspot:9", "kind": "do_not_call"}])["action"] == "skip"


# ---- GTM-05 inbound
def test_inbound_guard_and_free_email(code):
    bad = code.run("gtm-05", "Normalize and guard", [{"body": {"email": "x@gmail.com"}}])[0]
    assert bad["valid"] is False and "company_domain" in bad["missing"]
    ok = code.run("gtm-05", "Normalize and guard", [{"body": {"email": "Ana@Firma.example", "first_name": "Ana", "form": "demo"}}])[0]
    assert ok["valid"] and ok["lead"]["domain"] == "firma.example" and ok["lead"]["intent"] == "demo"


def test_inbound_tiers(code):
    cfg = {"owner_ids": "11,22", "hot_intents": "demo,pricing", "min_employees": 200, "countries": "DE,AT,CH"}
    lead = {"email": "ana@firma.example", "intent": "demo", "employees": 800, "country": "DE", "title": "Head of Sales", "free_email": False}
    out = code.run("gtm-05", "Tier and owner", [{"action": "write", "contact_id": "5", "owner_id": None}],
                   {"Config": [cfg], "Normalize and guard": [{"lead": lead}]})[0]
    assert out["tier"] == "hot" and out["owner_id"] in ("11", "22") and out["task_due"]
    free = dict(lead, free_email=True)
    out = code.run("gtm-05", "Tier and owner", [{"owner_id": "33"}], {"Config": [cfg], "Normalize and guard": [{"lead": free}]})[0]
    assert out["tier"] == "cold" and out["owner_id"] == "33"


# ---- GTM-06 sequence engine
def seq_cfg(built):
    wf = built["gtm-06-outbound-sequence-engine"]
    c = next(n for n in wf["nodes"] if n["name"] == "Config")
    v = {a["name"]: a["value"] for a in c["parameters"]["assignments"]["assignments"]}
    v["now"] = NOW
    return v


def test_sequence_sends_due_skips_suppressed_threads_followups(code, built):
    rows = [
        {"contact_key": "a", "email": "a@one.example", "first_name": "A", "company": "One", "status": "active", "step": 0, "next_due_at": "2026-11-29T08:00:00Z", "opener": "Saw your hiring."},
        {"contact_key": "b", "email": "b@blocked.example", "status": "active", "step": 1, "next_due_at": "2026-11-29T08:00:00Z"},
        {"contact_key": "c", "email": "c@two.example", "first_name": "C", "status": "active", "step": 1, "next_due_at": "2026-11-29T08:00:00Z", "last_message_id": "m1"},
        {"contact_key": "d", "email": "d@three.example", "status": "active", "step": 0, "next_due_at": "2026-12-05T08:00:00Z"},
        {"contact_key": "e", "email": "e@four.example", "status": "active", "step": 3, "next_due_at": "2026-11-29T08:00:00Z"},
        {"contact_key": "f", "email": "f@five.example", "status": "replied", "step": 1, "next_due_at": "2026-11-29T08:00:00Z"},
    ]
    out = {o["contact_key"]: o for o in code.run("gtm-06", "Pick sends", [{}], {"Config": [seq_cfg(built)], "Get suppression list": [{"key": "blocked.example"}], "Get due contacts": rows})}
    assert out["a"]["action"] == "send_first" and "A, a question about One" in out["a"]["subject"] and "Saw your hiring." in out["a"]["body"]
    assert out["a"]["next_due_at"].startswith("2026-12-03")
    assert out["b"]["action"] == "suppress"
    assert out["c"]["action"] == "send_followup" and out["c"]["subject"] == ""
    assert "d" not in out and "f" not in out
    assert out["e"]["action"] == "complete"


def test_sequence_cap(code, built):
    cfg = dict(seq_cfg(built), max_sends_per_run=2)
    rows = [{"contact_key": str(i), "email": f"p{i}@x{i}.example", "status": "active", "step": 0, "next_due_at": "2026-11-01T00:00:00Z"} for i in range(5)]
    out = code.run("gtm-06", "Pick sends", [{}], {"Config": [cfg], "Get suppression list": [{}], "Get due contacts": rows})
    assert len(out) == 2


def test_sequence_advance_last_step_completes(code):
    p = {"contact_key": "a", "action": "send_first", "next_step": 3, "next_due_at": None}
    out = code.run("gtm-06", "Advance state", [{"id": "msg-1", "threadId": "t-1"}], {"Pick sends": [p]})[0]
    assert out["status"] == "completed" and out["last_message_id"] == "msg-1"


# ---- GTM-07 replies
def test_reply_clean_strips_quotes_and_detects_auto(code):
    m = {"id": "1", "threadId": "t", "subject": "Re: question", "from": {"value": [{"address": "Ana@Firma.example"}]},
         "text": "Yes, let's talk Tuesday.\n\nOn Mon, 30 Nov 2026 at 09:00 Swarno wrote:\n> Hi Ana", "payload": {"headers": []}}
    out = code.run("gtm-07", "Clean reply", [{}], {"Watch replies": [m]})[0]
    assert out["text"] == "Yes, let's talk Tuesday." and out["from"] == "ana@firma.example" and out["auto_reply"] is False
    ooo = dict(m, subject="Automatic reply: Abwesend", payload={"headers": [{"name": "Auto-Submitted", "value": "auto-replied"}]})
    assert code.run("gtm-07", "Clean reply", [{}], {"Watch replies": [ooo]})[0]["auto_reply"] is True


@pytest.mark.parametrize("cat,conf,action", [("interested", 0.9, "handoff"), ("unsubscribe", 0.95, "suppress"),
                                              ("not_now", 0.8, "snooze"), ("interested", 0.5, "human_review"), ("other", 0.9, "human_review")])
def test_reply_plan(code, cat, conf, action):
    cfg = {"min_confidence": 0.75, "snooze_days": 60}
    out = code.run("gtm-07", "Plan actions", [{"output": {"category": cat, "confidence": conf, "summary": "s"}}],
                   {"Config": [cfg], "Clean reply": [{"from": "ana@firma.example", "auto_reply": False, "text": "t"}]})[0]
    assert out["action"] == action
    if action == "human_review":
        assert out["status"] == "paused_review"


# ---- GTM-08 calls
def test_call_contract_guard(code):
    ok = code.run("gtm-08", "Map outcome", [{"body": {"$status": "nicht_erreicht", "crm_contact_id": "9", "$call_id": "c1"}}])[0]
    assert ok["outcome"] == "no_answer"
    with pytest.raises(RuntimeError, match="contract broken"):
        code.run("gtm-08", "Map outcome", [{"body": {"$status": "brand_new_status", "crm_contact_id": "9", "$call_id": "c2"}}])


def test_call_plan_writes(code):
    cfg = {"max_attempts": 3}
    base = {"call_id": "c1", "contact_id": "9", "notes": "", "received_at": NOW, "attempt": 1}
    dnc = code.run("gtm-08", "Plan CRM writes", [cfg], {"Config": [cfg], "Ignore repeated call ids": [dict(base, outcome="do_not_call")]})
    assert dnc[0]["side_effect"] == "suppress" and any(o["method"] == "PATCH" and o["body"]["properties"]["phone"] == "" for o in dnc)
    last = code.run("gtm-08", "Plan CRM writes", [cfg], {"Config": [cfg], "Ignore repeated call ids": [dict(base, outcome="no_answer", attempt=3)]})
    assert [o["method"] for o in last] == ["POST", "PATCH"]
    retry = code.run("gtm-08", "Plan CRM writes", [cfg], {"Config": [cfg], "Ignore repeated call ids": [dict(base, outcome="no_answer", attempt=1)]})
    due = datetime.fromisoformat(retry[1]["body"]["properties"]["hs_timestamp"].replace("Z", "+00:00"))
    assert due.weekday() < 5


# ---- GTM-09 champions
def test_champion_moved(code):
    row = {"name": "Lena", "linkedin_url": "u", "last_company_domain": "old.example", "last_title": "Head of Ops"}
    out = code.run("gtm-09", "Detect change", [{"data": {"job_company_website": "https://www.new.example", "job_title": "COO"}}], {"Get champions": [row]})[0]
    assert out["change"] == "moved" and out["current_company_domain"] == "new.example"
    same = code.run("gtm-09", "Detect change", [{"data": {"job_company_website": "old.example", "job_title": "head of ops"}}], {"Get champions": [row]})[0]
    assert same["change"] == "same"


# ---- GTM-10 meeting prep
def test_meeting_attendees_drop_internal(code):
    ev = {"id": "e1", "summary": "Intro", "start": {"dateTime": NOW}, "attendees": [{"email": "me@yourcompany.com"}, {"email": "Ana@Firma.example", "displayName": "Ana"}, {"email": "room@resource.calendar.google.com", "resource": True}]}
    out = code.run("gtm-10", "External attendees", [ev], {"Config": [{"own_domains": "yourcompany.com"}]})
    assert [o["email"] for o in out] == ["ana@firma.example"]


# ---- GTM-11 digest
def test_digest_alerts_on_zero(code):
    nodes = {"Config": [{"minimums_json": json.dumps({"new_contacts": 5})}], "Contacts created": [{"total": 0}], "Deals created": [{"total": 2}], "Meetings booked": [{"total": 1}]}
    assert code.run("gtm-11", "Build digest", [{}], nodes)[0]["alert"] is True
    nodes["Contacts created"] = [{"total": 9}]
    assert code.run("gtm-11", "Build digest", [{}], nodes)[0]["alert"] is False


# ---- GTM-12 hiring signals
def test_jobs_flatten_all_three_boards(code):
    cfg = {"persona_regex": "(sales|account executive|vertrieb)"}
    accts = [{"domain": "g.example", "name": "G", "ats": "greenhouse", "board_token": "g"},
             {"domain": "l.example", "name": "L", "ats": "lever", "board_token": "l"},
             {"domain": "a.example", "name": "A", "ats": "ashby", "board_token": "a"}]
    inp = [{"jobs": [{"id": 1, "title": "Account Executive DACH", "location": {"name": "Berlin"}, "absolute_url": "u1"}, {"id": 2, "title": "Backend Engineer"}]},
           {"id": "x9", "text": "Head of Vertrieb", "categories": {"location": "Munich"}, "hostedUrl": "u2", "createdAt": 1764000000000},
           {"jobs": [{"id": "a1", "title": "Sales Development Rep", "location": "Remote", "jobUrl": "u3"}]}]
    out = code.run("gtm-12", "Flatten and match", inp, {"Config": [cfg], "Get watched accounts": accts})
    assert [o["dedupe_key"] for o in out] == ["greenhouse:g:1", "lever:l:x9", "ashby:a:a1"]


# ---- GTM-01, GTM-00
def test_competitor_change_detection(code):
    comp = {"name": "Rival", "domain": "rival.example", "last_snapshot_json": json.dumps({"pricing": "EUR 49", "positioning": "x"})}
    resp = {"choices": [{"message": {"content": json.dumps({"pricing": "EUR 59", "positioning": "x"})}}], "citations": ["https://rival.example/pricing"]}
    out = code.run("gtm-01", "Parse and compare", [resp], {"Get competitors": [comp]})[0]
    assert out["changed_fields"] == ["pricing"] and out["citations"]


def test_error_alert_format(code):
    ev = {"execution": {"lastNodeExecuted": "Ask Hunter", "error": {"message": "401"}, "url": "https://n8n/x"}, "workflow": {"name": "GTM-03"}}
    out = code.run("gtm-00-", "Format alert", [{}], {"On workflow error": [ev]})[0]
    assert "GTM-03" in out["text"] and "Ask Hunter" in out["text"]


def test_silent_watch(code):
    nodes = {"Config": [{"expected_hours_json": json.dumps({"GTM-07 Reply triage": 1})}],
             "Get active workflows": [{"data": [{"id": "w1", "name": "GTM-07 Reply triage", "active": True}]}],
             "Get recent executions": [{"data": [{"workflowId": "w1", "startedAt": "2020-01-01T00:00:00Z"}]}]}
    assert code.run("gtm-00b", "Find silent workflows", [{}], nodes)[0]["stale_count"] == 1
