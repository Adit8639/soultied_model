"""Soultied seat machine: a simple working model of Team ARTHA's idea.
Mock couples, written templates (no AI calls), the same rules and 8 checks as our machine."""
import re
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Soultied seat machine", page_icon="🪑", layout="wide")

INK, PAPER, LIGHT = "#2B1E1C", "#F4E8D0", "#FFF8EA"
TERRA, SAGE, BUTTER, COCOA, NIGHT = "#B8674F", "#8A9A72", "#E2B359", "#7A5A48", "#1B1F3A"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Pixelify+Sans:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stApp, .stMarkdown, p, li, label, button, input, textarea, div, span, h1, h2, h3, h4 {{
  font-family: 'Pixelify Sans', monospace !important; }}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{ background: {PAPER} !important; color: {INK} !important; }}
.stApp p, .stApp li, .stApp label, .stApp span, .stApp h1, .stApp h2, .stApp h3, .stApp h4 {{ color: {INK}; }}
.block-container {{ padding-top: 3.2rem; max-width: 1250px; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ background: {LIGHT}; border: 2px solid {INK} !important;
  border-radius: 4px !important; box-shadow: 4px 4px 0 {INK}; }}
[data-testid="stMetric"] {{ background: {LIGHT}; border: 2px solid {INK}; border-radius: 4px; padding: 10px 14px;
  box-shadow: 3px 3px 0 {INK}; }}
[data-testid="stMetricValue"] {{ color: {INK} !important; font-size: 2.1rem !important; }}
[data-testid="stMetricLabel"] p {{ color: {COCOA} !important; font-size: 0.95rem !important; }}
.stButton button {{ background: {LIGHT}; color: {INK}; border: 2px solid {INK}; border-radius: 3px;
  box-shadow: 3px 3px 0 {INK}; font-size: 1rem; }}
.stButton button:hover {{ background: {BUTTER}; color: {INK}; border-color: {INK}; }}
.stButton button[kind="primary"] {{ background: {TERRA}; color: {LIGHT}; }}
.stTabs [data-baseweb="tab"] {{ font-size: 1.15rem; color: {COCOA}; }}
.stTabs [aria-selected="true"] {{ color: {TERRA} !important; }}
.stTabs [data-baseweb="tab-highlight"] {{ background: {TERRA}; }}
[data-baseweb="select"] > div, .stTextArea textarea {{ background: {LIGHT} !important; color: {INK} !important; border: 2px solid {INK} !important; }}
.topbar {{ background: {NIGHT}; color: {PAPER}; padding: 14px 22px; border: 2px solid {INK}; box-shadow: 4px 4px 0 {INK};
  display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; }}
.topbar b {{ font-size: 1.6rem; color: {PAPER}; }} .topbar span {{ color: {BUTTER}; font-size: 0.95rem; }}
.chip {{ display: inline-block; border: 1.5px solid {INK}; padding: 1px 8px; margin: 2px 4px 2px 0; font-size: 0.8rem;
  background: {PAPER}; color: {INK}; }}
.chip.seat {{ background: {TERRA}; color: {LIGHT}; }} .chip.find {{ background: {SAGE}; color: {LIGHT}; }}
.chip.grow {{ background: {BUTTER}; }} .chip.week {{ background: {NIGHT}; color: {PAPER}; }}
.ok {{ color: #4E6B3A; }} .bad {{ color: #A23B2A; font-weight: 600; }} .na {{ color: #A89580; }}
.note {{ background: white; border: 1.5px dashed {COCOA}; padding: 10px 12px; margin: 6px 0; white-space: pre-wrap; }}
.card {{ background: {LIGHT}; border: 2px solid {INK}; box-shadow: 3px 3px 0 {INK}; padding: 10px; }}
.card h4 {{ margin: 4px 0; font-size: 1.25rem; }} .small {{ font-size: 0.85rem; color: {COCOA}; }}
.hidden {{ background: {INK}; color: {INK}; letter-spacing: 2px; padding: 0 6px; }}
.join {{ background: {TERRA}; color: {LIGHT}; padding: 6px 10px; display: inline-block; margin-top: 6px; }}
</style>""", unsafe_allow_html=True)

# ---------------------------------------------------------------- data (mock, case event format)
NOW = datetime(2026, 12, 1, 20, 30, tzinfo=ZoneInfo("Asia/Kolkata"))  # Tue 1 Dec, 8:30 PM IST

PLACES = [  # one row per half-empty or live place
    dict(id="plc_7f3a91", b="Aanya", b_tz="Asia/Kolkata", b_city="Kolkata", p="Rohan", p_tz="America/Toronto",
         p_city="Toronto", hours=30, shared=True, opened=False, joined=False, notes_week=1, consent=["email", "in-room"]),
    dict(id="plc_2c81d0", b="Emma", b_tz="America/New_York", b_city="Boston", p="Liam", p_tz="Europe/Dublin",
         p_city="Dublin", hours=3, shared=False, opened=False, joined=False, notes_week=0, consent=["email"]),
    dict(id="plc_9b44e2", b="Priya", b_tz="Asia/Kolkata", b_city="Bengaluru", p="Arjun", p_tz="America/New_York",
         p_city="New York", hours=40, shared=True, opened=True, joined=False, notes_week=1, consent=["email", "push"]),
    dict(id="plc_51aa07", b="Ava", b_tz="Europe/London", b_city="London", p="Noah", p_tz="Australia/Sydney",
         p_city="Sydney", hours=62, shared=True, opened=True, joined=False, notes_week=3, consent=["email"]),
    dict(id="plc_c03f19", b="Fatima", b_tz="Asia/Dubai", b_city="Dubai", p="Omar", p_tz="Europe/Berlin",
         p_city="Berlin", hours=22, shared=True, opened=False, joined=False, notes_week=0, consent=["email"],
         edited="Revolutionise your relationship!!! Unlock premium engagement features now 🚀🔥"),
    dict(id="plc_e77b2c", b="Sara", b_tz="America/Toronto", b_city="Toronto", p="Ken", p_tz="Asia/Tokyo",
         p_city="Tokyo", hours=76, shared=True, opened=False, joined=False, notes_week=2, consent=["email"]),
]
COUPLES = [  # seated couples for Keep & grow
    dict(id="plc_a11e5f", a="Naina", a_city="Kolkata", b="Raghav", b_city="Singapore", event="limit_reached",
         active=[True, True], visit=False),
    dict(id="plc_d2b9c4", a="Mia", a_city="Melbourne", b="Owen", b_city="Auckland", event="limit_reached",
         active=[True, False], visit=False),
    dict(id="plc_f08c3a", a="Zoe", a_city="Delhi", b="Jay", b_city="Toronto", event="went_quiet",
         active=[False, False], visit=True),
    dict(id="plc_b5e6d1", a="Ishaan", a_city="Mumbai", b="Tara", b_city="London", event="went_quiet",
         active=[True, False], visit=False),
]
POSTS = [
    dict(src="r/LongDistance", text="He moves to Toronto for his masters on Jan 6. How do you actually spend time "
         "together? Any apps that aren't cringe?", allows=True),
    dict(src="r/LongDistance", text="First week apart and it feels weird. How do you keep the evenings from feeling "
         "empty?", allows=True),
    dict(src="r/studyAbroad", text="Visa interview next week, if it goes through we'll be 9 hours apart.", allows=False),
    dict(src="r/relationships", text="I don't feel safe with my partner anymore and I don't know who to talk to.",
         allows=False),
    dict(src="r/LongDistance", text="im 16 and my bf is moving to another city, any app ideas?", allows=True),
]

STUCK = [(72, "stop", "Stop: 72 hours passed"), (60, "last", "Last note"), (34, "opened", "Opened, not joined"),
         (20, "not_opened", "Sent, not opened"), (2, "not_sent", "Link not sent")]
HYPE = ["revolutionise", "revolutionize", "unlock", "premium engagement", "don't miss", "act now", "limited time"]


# ---------------------------------------------------------------- engine
def stuck_point(pl):
    """Put a half-empty place at one stuck point, from its events and age."""
    if pl["joined"]:
        return None, "Both seated"
    h = pl["hours"]
    if h >= 72:
        return "stop", "Stop: 72 hours passed"
    if not pl["shared"]:
        return ("not_sent", "Link not sent") if h >= 2 else (None, "Too early")
    if h >= 60:
        return "last", "Last note"
    if pl["opened"] and h >= 34:
        return "opened", "Opened, not joined"
    if not pl["opened"] and h >= 20:
        return "not_opened", "Sent, not opened"
    return None, "Waiting, too early for a note"


def send_time(b_tz, p_tz):
    """First half hour when the partner is in their evening (7:30 to 9 PM) and the builder is awake (6:30 AM to 10:30 PM)."""
    t = NOW.replace(minute=0 if NOW.minute < 30 else 30, second=0)
    for _ in range(96):
        t += timedelta(minutes=30)
        pt, bt = t.astimezone(ZoneInfo(p_tz)), t.astimezone(ZoneInfo(b_tz))
        p_ok = (19, 30) <= (pt.hour, pt.minute) <= (21, 0)
        b_ok = (6, 30) <= (bt.hour, bt.minute) <= (22, 30)
        if p_ok and b_ok:
            return bt, pt
    return None, None


def hm(t):
    return t.strftime("%I:%M %p").lstrip("0")


def fmt(t):
    return t.strftime("%a ") + hm(t)


def note_text(kind, pl, bt, pt):
    b, p = pl["b"], pl["p"]
    when = f"If you send this card around {fmt(bt)} your time, it lands near {fmt(pt)} for {p} in {pl['p_city']}."
    return {
        "not_sent": f"Hi {b}, your place is ready but {p} hasn't got the link yet. Here's a card with your room and "
                    f"{p}'s seat saved. {when}",
        "not_opened": f"Hi {b}, the link you sent {p} hasn't been opened yet. Links get buried in busy chats, so it's "
                      f"usually nothing. {when}",
        "opened": f"Hi {b}, {p} had a look but hasn't sat down yet. Today's letter is waiting for both of you, and "
                  f"your answer stays hidden until {p} joins. {when}",
        "last": f"Hi {b}, this is our last note about {p}'s seat. The room stays ready whenever you both are.",
    }[kind]


def checks(item):
    """The 8 checks. Each returns (status, reason): ok, fail or n/a."""
    t = item["text"]
    r = {}
    r["Consent and channel"] = ("ok", f"{item['channel']} allowed") if item["channel"] in item.get("consent", [item["channel"]]) \
        else ("fail", f"no consent for {item['channel']}")
    if item.get("bt") is not None:
        r["Their own time zone"] = ("ok", f"lands {fmt(item['bt'])} their time")
    else:
        r["Their own time zone"] = ("n/a", "")
    if item["stage"] == "Seat":
        n = item["notes_week"]
        r["3 notes a week"] = ("ok", f"note {n + 1} of 3") if n < 3 else ("fail", "3 notes already this week")
    else:
        r["3 notes a week"] = ("n/a", "")
    low = t.lower()
    hype = [w for w in HYPE if w in low]
    emoji = len(re.findall(r"[\U0001F300-\U0001FAFF]", t))
    if hype or t.count("!") > 1 or emoji > 1:
        r["Soultied voice"] = ("fail", "hype: " + ", ".join(hype + (["too many !"] if t.count("!") > 1 else [])
                                                           + (["emoji"] if emoji > 1 else [])))
    else:
        r["Soultied voice"] = ("ok", "plain, cosy, clear")
    pii = re.search(r"[\w.]+@[\w.]+|\+?\d[\d -]{8,}", t)
    r["No personal data"] = ("fail", "contact detail in text") if pii else ("ok", "nothing personal")
    r["Partner never contacted"] = ("ok", f"goes to {item['to']}, who signed up") if item["to_signed_up"] \
        else ("fail", "recipient never signed up")
    if item.get("plus"):
        r["Plus only if both active"] = ("ok", "both in this week") if all(item["active"]) \
            else ("fail", "only one of them was in this week")
    else:
        r["Plus only if both active"] = ("n/a", "")
    if item["stage"] == "Find" and item.get("names"):
        good = item["allows"] and "I make Soultied" in t
        r["Community rules"] = ("ok", "group allows apps, 'I make Soultied'") if good else ("fail", "group rules")
    else:
        r["Community rules"] = ("n/a", "")
    return r


def first_week(a, a_tz, b, b_tz):
    """Find evening hours both share on a weekday. If none, use a weekend slot when both are awake."""
    day = datetime(2026, 12, 2, 0, 0, tzinfo=ZoneInfo(a_tz))
    shared = []
    for h in range(24 * 2):
        t = day + timedelta(minutes=30 * h)
        ta, tb = t, t.astimezone(ZoneInfo(b_tz))
        if 18 <= ta.hour <= 22 and 18 <= tb.hour <= 22:
            shared.append(t)
    if shared:
        slot = f"Weeknights {hm(shared[0])} {a} / {hm(shared[0].astimezone(ZoneInfo(b_tz)))} {b}"
    else:
        sat = datetime(2026, 12, 5, 19, 30, tzinfo=ZoneInfo(a_tz))
        slot = f"Saturday {hm(sat)} {a} / {hm(sat.astimezone(ZoneInfo(b_tz)))} {b}"
    return bool(shared), slot


def run_hourly(joined_rohan):
    items, log = [], []
    for pl in PLACES:
        pl = dict(pl)
        if pl["id"] == "plc_7f3a91" and joined_rohan:
            pl["joined"] = True
        kind, label = stuck_point(pl)
        if pl["joined"]:
            has, slot = first_week(pl["b"], pl["b_tz"], pl["p"], pl["p_tz"])
            txt = (f"Your first week, {pl['b']} and {pl['p']}. You share no evening, so live things go to the weekend: "
                   f"{slot}. Weekdays: open the letter, leave a note on the wall, feed Mochi." if not has else
                   f"Your first week. Movie night fits {slot}.")
            items.append(dict(stage="Week 1", label="First-week plan", who=f"{pl['b']} + {pl['p']}", to="both, in the room",
                              to_signed_up=True, channel="in-room", text=txt, place=pl, bt=None))
            log.append(f"{pl['b']} + {pl['p']}: partner_joined arrived. The waiting note was cancelled before it went out.")
            continue
        if kind is None:
            log.append(f"{pl['b']} → {pl['p']}: {label}.")
            continue
        if kind == "stop":
            log.append(f"{pl['b']} → {pl['p']}: 72 hours passed. No more notes, nobody is chased.")
            continue
        bt, pt = send_time(pl["b_tz"], pl["p_tz"])
        text = pl.get("edited") or note_text(kind, pl, bt, pt)
        items.append(dict(stage="Seat", label=label, who=f"{pl['b']} → {pl['p']}", to=pl["b"], to_signed_up=True,
                          channel="email", consent=pl["consent"], text=text, bt=bt, pt=pt,
                          notes_week=pl["notes_week"], place=pl,
                          edited=bool(pl.get("edited"))))
    for c in COUPLES:
        if c["event"] == "limit_reached":
            txt = ("You've used this month's three free movie nights. Plus gives you as many as you like. "
                   "One of you pays, you both get it. ₹149 a month.")
            items.append(dict(stage="Keep & grow", label="Plus at the movie-night limit", who=f"{c['a']} + {c['b']}",
                              to="both, in the room", to_signed_up=True, channel="in-room", text=txt, plus=True,
                              active=c["active"], couple=c, bt=None))
        elif c["visit"]:
            log.append(f"{c['a']} + {c['b']}: quiet during a visit countdown. Good news, nothing sent.")
        else:
            quiet = c["b"] if c["active"][0] else c["a"]
            txt = f"{quiet} hasn't opened this week's letters yet. No rush, they'll be there when you're both in."
            items.append(dict(stage="Keep & grow", label="One gentle note", who=f"{c['a']} + {c['b']}",
                              to=c["a"] if c["active"][0] else c["b"], to_signed_up=True, channel="in-room",
                              text=txt, couple=c, bt=None))
    for po in POSTS:
        low = po["text"].lower()
        if any(w in low for w in ["safe", "abuse", "hurt myself"]) or re.search(r"\b(1[0-7])\b", low):
            log.append(f"Post in {po['src']}: sensitive or under 18. Left alone.")
            continue
        asks_app = "app" in low
        asks_help = "how" in low or "?" in po["text"]
        if asks_app and po["allows"]:
            txt = ("Pick two fixed evenings a week and treat them like plans. Weekends help when your evenings don't "
                   "meet. For apps: I make Soultied, a small shared room where you can watch a film together. "
                   "Plenty of couples do fine with a call and a shared playlist too.")
            items.append(dict(stage="Find", label="Reply, names Soultied", who=po["src"], to="posted by hand",
                              to_signed_up=True, channel="by hand", text=txt, names=True, allows=po["allows"],
                              post=po, bt=None))
        elif asks_help:
            txt = ("What helped us: one fixed evening for a call, one thing you do at the same time (a film, a game, "
                   "cooking), and a small note on the days you can't talk.")
            items.append(dict(stage="Find", label="Reply, help only", who=po["src"], to="posted by hand",
                              to_signed_up=True, channel="by hand", text=txt, names=False, allows=po["allows"],
                              post=po, bt=None))
        else:
            log.append(f"Post in {po['src']}: signal only (visa wait). Added to the moments calendar.")
    for it in items:
        it["checks"] = checks(it)
        it["held"] = any(s == "fail" for s, _ in it["checks"].values())
    return items, log


# ---------------------------------------------------------------- pixel art
def room_svg(two=False, w=260):
    px = []

    def r(x, y, ww, hh, c):
        px.append(f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" fill="{c}"/>')
    r(0, 0, 32, 20, "#E9D3B0"); r(0, 15, 32, 5, COCOA); r(0, 15, 32, 1, "#5E4436")
    r(3, 3, 7, 6, NIGHT); r(6, 3, 1, 6, "#E9D3B0"); r(3, 6, 7, 1, "#E9D3B0")
    for sx, sy in [(4, 4), (8, 4), (5, 7), (9, 8)]:
        r(sx, sy, 1, 1, BUTTER)
    r(22, 7, 8, 9, "#8C6E5C"); r(23, 10, 6, 6, INK); r(24, 12, 4, 4, TERRA); r(25, 11, 2, 3, BUTTER); r(25, 13, 2, 2, "#F6E27A")
    r(9, 11, 12, 3, TERRA); r(8, 10, 2, 5, "#9A5440"); r(20, 10, 2, 5, "#9A5440"); r(9, 13, 12, 2, "#9A5440")
    r(11, 7, 3, 3, "#E8B48F"); r(11, 6, 3, 1, INK); r(11, 10, 3, 2, SAGE)
    if two:
        r(16, 7, 3, 3, "#C98E6B"); r(16, 6, 3, 1, "#4A2E22"); r(16, 10, 3, 2, BUTTER)
    else:
        px.append(f'<rect x="16" y="7" width="3" height="5" fill="none" stroke="{LIGHT}" stroke-width="0.3" '
                  f'stroke-dasharray="0.6 0.4"/>')
    r(4, 13, 3, 2, "#D9C9A8"); r(4, 12, 1, 1, "#D9C9A8"); r(6, 12, 1, 1, "#D9C9A8")
    h = int(w * 20 / 32)
    return (f'<svg viewBox="0 0 32 20" width="{w}" height="{h}" shape-rendering="crispEdges" '
            f'style="border:2px solid {INK}">{"".join(px)}</svg>')


def seat_card(b, p, two=False):
    ans = "Dance in the kitchen, obviously." if two else '<span class="hidden">██████████</span>'
    return f"""<div class="card"><span class="chip seat">A seat saved for you</span>
<h4>{b} saved you a seat.</h4>{room_svg(two)}
<div class="small" style="margin-top:6px">Today's letter</div><b>Sing in the shower, or dance in the kitchen?</b>
<div class="small">{b}'s answer: {ans} {'' if two else '(shows when you sit down)'}</div>
<div class="join">soultied.app/join/7f3a91</div></div>"""


def check_html(ch):
    out = []
    for name, (s, why) in ch.items():
        if s == "ok":
            out.append(f'<div class="ok">✓ {name}: <span class="small">{why}</span></div>')
        elif s == "fail":
            out.append(f'<div class="bad">✗ {name}: {why}</div>')
        else:
            out.append(f'<div class="na">· {name}: not needed</div>')
    return "".join(out)


# ---------------------------------------------------------------- UI
st.markdown(f"""<div class="topbar"><div><b>Soultied · seat machine</b><br>
<span>Find · Seat · Keep & grow · nothing leaves until a person approves</span></div>
<div style="text-align:right"><span>Tue 1 Dec, 8:30 PM IST</span><br><span>mock couples · written templates</span></div></div>""",
            unsafe_allow_html=True)

ss = st.session_state
for k, v in dict(ran=False, joined=False, approved=False, sent=False).items():
    ss.setdefault(k, v)

tab1, tab2, tab3 = st.tabs(["① The desk", "② One couple", "③ Impact"])

# ---------------- TAB 1
with tab1:
    c1, c2, c3, c4 = st.columns([1.2, 1.2, 1.2, 1])
    if c1.button("▶ Run the hourly job", type="primary", width="stretch"):
        ss.ran, ss.approved, ss.sent = True, False, False
    if c2.button("Rohan sits down", width="stretch", disabled=not ss.ran):
        ss.joined = True
    if c3.button("Approve all that passed", width="stretch", disabled=not ss.ran):
        ss.approved = True
    if c4.button("Send approved", width="stretch", disabled=not ss.approved):
        ss.sent = True

    if not ss.ran:
        with st.container(border=True):
            st.markdown("### 840 of 1,464 places never got their second person.")
            st.markdown("Each hour the machine looks at every half-empty place, finds where the invite got stuck, "
                        "and writes **one note to the person who built it**. Press **Run the hourly job**.")
    else:
        items, log = run_hourly(ss.joined)
        waiting = [i for i in items if not i["held"]]
        held = [i for i in items if i["held"]]
        m = st.columns(5)
        m[0].metric("Waiting for you", len(waiting))
        m[1].metric("Held back by a check", len(held))
        m[2].metric("Empty seats helped", sum(1 for i in items if i["stage"] == "Seat"))
        m[3].metric("Left alone", len(log))
        m[4].metric("Sent today", len(waiting) if ss.sent else 0)
        if ss.sent:
            st.success(f"{len(waiting)} items sent (dry run). Replies moved to 'ready to post by hand'. "
                       f"{len(held)} held items stay on the desk until someone edits them.")
        elif ss.approved:
            st.info(f"{len(waiting)} items approved. Held items are never approved in a batch.")

        view = st.radio("Show", ["Waiting", "Held back", "What it chose not to do"], horizontal=True,
                        label_visibility="collapsed")
        show = waiting if view == "Waiting" else held if view == "Held back" else None
        if show is None:
            with st.container(border=True):
                for line in log:
                    st.markdown(f"- {line}")
        else:
            cls = {"Seat": "seat", "Find": "find", "Keep & grow": "grow", "Week 1": "week"}
            for it in show:
                with st.container(border=True):
                    left, right = st.columns([1.5, 1])
                    with left:
                        st.markdown(f'<span class="chip {cls[it["stage"]]}">{it["stage"]}</span>'
                                    f'<span class="chip">{it["label"]}</span><span class="chip">{it["channel"]}</span>',
                                    unsafe_allow_html=True)
                        st.markdown(f"**{it['who']}** · to: {it['to']}")
                        if it["stage"] == "Find":
                            st.markdown(f'<div class="small">Post: "{it["post"]["text"]}"</div>', unsafe_allow_html=True)
                        st.markdown(f'<div class="note">{it["text"]}</div>', unsafe_allow_html=True)
                        if it.get("edited"):
                            st.markdown('<div class="small">Someone edited this draft before approving it.</div>',
                                        unsafe_allow_html=True)
                    with right:
                        if it["stage"] == "Seat" and not it["held"] and it["place"]["id"] == "plc_7f3a91":
                            st.markdown(seat_card(it["place"]["b"], it["place"]["p"]), unsafe_allow_html=True)
                        elif it["stage"] == "Week 1":
                            st.markdown(f'<div class="card"><h4>Both seats filled</h4>{room_svg(True)}</div>',
                                        unsafe_allow_html=True)
                        st.markdown(check_html(it["checks"]), unsafe_allow_html=True)

# ---------------- TAB 2
with tab2:
    names = {f"{p['b']} ({p['b_city']}) → {p['p']} ({p['p_city']})": p for p in PLACES}
    left, right = st.columns([1, 1.1])
    with left:
        with st.container(border=True):
            pick = st.selectbox("Couple", list(names))
            base = names[pick]
            hrs = st.slider("Hours since the place was built", 0, 80, int(base["hours"]))
            a, b, c = st.columns(3)
            shared = a.toggle("Link shared", value=base["shared"])
            opened = b.toggle("Link opened", value=base["opened"], disabled=not shared)
            joined = c.toggle("Partner joined", value=False)
            pl = dict(base, hours=hrs, shared=shared, opened=opened and shared, joined=joined)
            kind, label = stuck_point(pl)
        fig = go.Figure()
        fig.add_shape(type="line", x0=0, x1=72, y0=0, y1=0, line=dict(color=INK, width=4))
        marks = [(2, "Link not sent"), (20, "Not opened"), (34, "Opened, not joined"), (60, "Last note"), (72, "Stop")]
        for k, (x, t) in enumerate(marks):
            fig.add_trace(go.Scatter(x=[x], y=[0], mode="markers+text", text=[f"{x} h<br>{t}"],
                                     textposition="bottom center" if k % 2 == 0 else "top center", marker=dict(size=14, color=TERRA, symbol="square"),
                                     textfont=dict(family="Pixelify Sans", color=INK, size=12), hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=[min(hrs, 80)], y=[0.75], mode="markers+text", text=["now"],
                                 textposition="top center", marker=dict(size=18, color=SAGE if joined else NIGHT,
                                                                        symbol="triangle-down"),
                                 textfont=dict(family="Pixelify Sans", color=INK, size=13), hoverinfo="skip"))
        fig.update_layout(height=230, showlegend=False, margin=dict(l=10, r=10, t=10, b=10),
                          paper_bgcolor=LIGHT, plot_bgcolor=LIGHT,
                          xaxis=dict(range=[-9, 82], visible=False), yaxis=dict(range=[-1.1, 1.3], visible=False))
        with st.container(border=True):
            st.markdown("**The 72-hour clock**")
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    with right:
        with st.container(border=True):
            if joined:
                has, slot = first_week(pl["b"], pl["b_tz"], pl["p"], pl["p_tz"])
                st.markdown(f"### {pl['p']} sat down")
                st.markdown(f"Any waiting note is **cancelled**. The first week is planned around the hours they share.")
                st.markdown(f"**Shared evening?** {'Yes' if has else 'No'} · **Live things:** {slot}")
                st.markdown("**Weekdays:** letters, the wall, Fireflies, things that work turn by turn.")
                st.markdown(seat_card(pl["b"], pl["p"], two=True), unsafe_allow_html=True)
            elif kind in (None, "stop"):
                st.markdown(f"### {label}")
                st.markdown("No note goes out. " + ("We stop at 72 hours so nobody is chased."
                                                    if kind == "stop" else "The machine waits for the next stuck point."))
                st.markdown(room_svg(False, 300), unsafe_allow_html=True)
            else:
                bt, pt = send_time(pl["b_tz"], pl["p_tz"])
                st.markdown(f"### Stuck point: {label}")
                st.markdown(f"**One note to {pl['b']}**, never to {pl['p']}, who hasn't signed up.")
                st.markdown(f'<div class="note">{note_text(kind, pl, bt, pt)}</div>', unsafe_allow_html=True)
                t1, t2 = st.columns(2)
                t1.metric(f"{pl['b']} gets it ({pl['b_city']})", fmt(bt))
                t2.metric(f"{pl['p']} sees it ({pl['p_city']})", fmt(pt))
                cap = "ok" if pl["notes_week"] < 3 else "held: 3 notes already this week"
                st.markdown(f'<div class="small">Notes this week: {pl["notes_week"]} of 3 · {cap}</div>',
                            unsafe_allow_html=True)
                st.markdown("**What the partner sees when it's forwarded**")
                st.markdown(seat_card(pl["b"], pl["p"]), unsafe_allow_html=True)

# ---------------- TAB 3
with tab3:
    PLACES_8W, SEAT0, WEEK2_0, PLUS0 = 1464, 624, 274, 20
    left, right = st.columns([1, 1.5])
    with left:
        with st.container(border=True):
            st.markdown("**Our assumptions** · 8 weeks, same 25,350 visitors")
            preset = st.radio("Case", ["Our plan", "Cautious", "Today"], horizontal=True)
            d = {"Our plan": (55, 52, 10, 9.0), "Cautious": (50, 48, 0, 8.0), "Today": (42.6, 43.9, 0, 7.3)}[preset]
            seat = st.slider("Second seat filled (%)", 40.0, 65.0, float(d[0]), 0.5,
                             help="Today 42.6%. Word of mouth already reaches 55%.")
            wk2 = st.slider("Both back in week 2 (%)", 40.0, 60.0, float(d[1]), 0.5, help="Today 43.9%")
            lift = st.slider("More sign-ups from Find (%)", 0, 20, int(d[2]))
            plus = st.slider("Plus starts in 30 days (% of week-2 couples)", 5.0, 12.0, float(d[3]), 0.5)
    places = round(PLACES_8W * (1 + lift / 100))
    seated = round(places * seat / 100)
    week2 = round(seated * wk2 / 100)
    plus_n = round(week2 * plus / 100)
    with right:
        m = st.columns(4)
        m[0].metric("Places", f"{places:,}", f"{places - PLACES_8W:+,}")
        m[1].metric("Both seated", f"{seated:,}", f"{seated - SEAT0:+,}")
        m[2].metric("Back in week 2", f"{week2:,}", f"{week2 - WEEK2_0:+,}")
        m[3].metric("Plus", plus_n, f"{plus_n - PLUS0:+}")
        steps = ["Places built", "Both seated", "Back in week 2", "Plus"]
        fig = go.Figure()
        fig.add_bar(name="Today", x=steps, y=[PLACES_8W, SEAT0, WEEK2_0, PLUS0], marker_color=COCOA,
                    text=[PLACES_8W, SEAT0, WEEK2_0, PLUS0], textposition="outside")
        fig.add_bar(name="With the machine", x=steps, y=[places, seated, week2, plus_n], marker_color=TERRA,
                    text=[places, seated, week2, plus_n], textposition="outside")
        fig.update_layout(barmode="group", height=330, paper_bgcolor=LIGHT, plot_bgcolor=LIGHT,
                          font=dict(family="Pixelify Sans", color=INK, size=14), margin=dict(l=10, r=10, t=30, b=10),
                          legend=dict(orientation="h", y=1.12), yaxis=dict(gridcolor="#E9D3B0"))
        with st.container(border=True):
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    # where the extra couples come from
    s1 = round(PLACES_8W * seat / 100 * 0.439) - WEEK2_0
    s2 = round(PLACES_8W * seat / 100 * wk2 / 100) - round(PLACES_8W * seat / 100 * 0.439)
    s3 = week2 - round(PLACES_8W * seat / 100 * wk2 / 100)
    a, b, c = st.columns([1.2, 1, 1])
    with a:
        with st.container(border=True):
            st.markdown(f"**Where the {week2 - WEEK2_0:+} week-2 couples come from**")
            fig2 = go.Figure(go.Bar(y=["Card and timing", "First-week plan", "Find"], x=[s1, s2, s3], orientation="h",
                                    marker_color=[TERRA, SAGE, BUTTER], text=[s1, s2, s3], textposition="outside",
                                    cliponaxis=False))
            fig2.update_layout(height=180, paper_bgcolor=LIGHT, plot_bgcolor=LIGHT, margin=dict(l=10, r=40, t=5, b=5),
                               font=dict(family="Pixelify Sans", color=INK, size=13), xaxis=dict(visible=False),
                               yaxis=dict(autorange="reversed"))
            st.plotly_chart(fig2, width="stretch", config={"displayModeBar": False})
    with b:
        with st.container(border=True):
            st.markdown("**Why the seat first**")
            st.metric("10 more points of second seat", "≈146 couples")
            st.markdown("Same as **23% more sign-ups**, with no new traffic or money.")
    with c:
        with st.container(border=True):
            st.markdown("**Cost and founder time**")
            x = st.slider("Volume (× today)", 1, 10, 1)
            ai = 150 * x
            email = 800 if x >= 5 else 0
            cost = ai + email + 300
            hours = 3.5 + (x - 1) * 2.5 / 9
            k1, k2 = st.columns(2)
            k1.metric("₹ / month", f"{cost:,}", f"limit ₹4,000", delta_color="off")
            k2.metric("Hours / week", f"{hours:.1f}")
            st.markdown(f'<div class="small">AI ₹{ai:,} · email ₹{email} · buffer ₹300</div>', unsafe_allow_html=True)
