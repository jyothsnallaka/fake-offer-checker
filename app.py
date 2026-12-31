import html
import time

import streamlit as st

from detector import analyse

st.set_page_config(page_title="OfferShield: Fake Job Checker", page_icon="🛡️", layout="wide")

st.markdown("""
<style>
.stApp {background: radial-gradient(circle at 15% 0%, #2a1d5c 0, #0b1020 45%);}
.block-container {max-width: 1100px; padding-top: 2.5rem;}
.stApp::before, .stApp::after {content:""; position:fixed; width:420px; height:420px; border-radius:50%; filter:blur(110px); opacity:.35; pointer-events:none; animation:drift 12s ease-in-out infinite alternate;}
.stApp::before {background:#7c5cff; top:-80px; right:-60px;}
.stApp::after {background:#00d4ff; bottom:-120px; left:-80px; animation-delay:-6s;}
@keyframes drift {to {transform:translate(-90px,110px) scale(1.25);}}
.nav {display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; padding:12px 22px; border-radius:50px; background:rgba(255,255,255,.05); border:1px solid rgba(255,255,255,.12); backdrop-filter:blur(12px);}
.logo {font-weight:800; font-size:1.25rem;}
.live {color:#3ddc97; font-size:.85rem;}
.split {display:flex; flex-wrap:wrap; gap:30px; align-items:center; margin:2.5rem 0 1.5rem;}
.split > div {flex:1; min-width:280px;}
.phone {position:relative; overflow:hidden; border-radius:24px; padding:22px; background:rgba(255,255,255,.06); border:1px solid rgba(255,255,255,.14); box-shadow:0 0 60px rgba(124,92,255,.35); animation:float 5s ease-in-out infinite;}
@keyframes float {50% {transform:translateY(-12px);}}
.beam {position:absolute; left:0; right:0; height:3px; background:#4fd8ff; box-shadow:0 0 22px 8px rgba(79,216,255,.45); animation:scan 2.8s linear infinite;}
@keyframes scan {from {top:0} to {top:100%}}
.bubble {background:#1b2342; border-radius:14px; padding:10px 14px; margin-bottom:10px;}
.verdict {background:rgba(255,93,108,.18); border:1px solid #ff5d6c; color:#ff8c97; border-radius:12px; padding:10px; text-align:center; font-weight:700;}
.badge {display:inline-block; padding:4px 14px; border:1px solid #7c5cff; border-radius:30px; font-size:.85rem; color:#c9bcff;}
.hero h1 {font-size:3.6rem; line-height:1.15; margin:.6rem 0 .3rem;
  background:linear-gradient(90deg,#b59cff,#4fd8ff); -webkit-background-clip:text; -webkit-text-fill-color:transparent;}
.hero p {color:#aeb7d4; font-size:1.1rem;}
.cards {display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:12px; margin:.6rem 0 1.2rem;}
.card {background:rgba(255,255,255,.05); border:1px solid rgba(255,255,255,.12); border-radius:18px; padding:18px; backdrop-filter:blur(10px); transition:.25s;}
.card:hover {transform:translateY(-6px); border-color:#7c5cff; box-shadow:0 12px 34px rgba(124,92,255,.4);}
.card b {display:block; margin-bottom:4px;}
.card span {color:#aeb7d4; font-size:.92rem;}
.stButton button {border-radius:12px; font-weight:600; width:100%;}
.stButton button[kind="primary"] {background:linear-gradient(90deg,#7c5cff,#2fb8ff); border:0; padding:.7rem;}
textarea {font-size:1rem !important;}
@keyframes rise {from {opacity:0; transform:translateY(16px);}}
.result {animation:rise .6s ease both; box-shadow:0 0 45px -8px var(--c); display:flex; gap:22px; align-items:center; flex-wrap:wrap; border-radius:20px; padding:22px; margin:1rem 0; border:2px solid var(--c); background:#151c33;}
.ring {width:130px; height:130px; border-radius:50%; display:flex; align-items:center; justify-content:center;
  background:conic-gradient(var(--c) calc(var(--v)*1%), #28335a 0);}
.ring div {width:100px; height:100px; border-radius:50%; background:#151c33; display:flex; align-items:center; justify-content:center; font-size:2rem; font-weight:700;}
.result h2 {color:var(--c); margin:0; padding:0;}
.sign {animation:rise .5s ease both; background:#151c33; border-left:5px solid #ff5d6c; border-radius:10px; padding:11px 15px; margin-bottom:8px;}
.message {background:#151c33; border-radius:14px; padding:16px; line-height:1.8;}
mark {background:#ffd54a; color:#111; border-radius:4px; padding:1px 4px;}
.foot {text-align:center; color:#7f89a8; font-size:.85rem; margin-top:2rem;}
.stTabs [data-baseweb="tab"] {font-size:1.1rem; padding:0 18px;}
</style>
""", unsafe_allow_html=True)

EXAMPLES = {
    "🚨 Fake offer": "Congratulations! You are selected for a work from home internship. No interview required. "
                    "Earn Rs. 40,000 per month. Pay Rs. 999 registration fee today to confirm your seat. Contact us on WhatsApp.",
    "⚠️ Doubtful offer": "Urgent hiring for data entry interns. Freshers can apply. Send your resume to hrteam.jobs@gmail.com today.",
    "✅ Genuine-looking": "Software Development Intern at BlueLeaf Technologies, Hyderabad. Duration: 6 months. Stipend: Rs. 15,000 "
                         "per month. Skills: Python and SQL basics. Selection: online test followed by a technical interview. "
                         "Apply through the careers page on our official website before 15 January.",
}


def use_example(value):
    st.session_state.offer = value


def highlight(text, spans):
    merged = []
    for start, end in sorted(spans):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    out, last = [], 0
    for start, end in merged:
        out.append(html.escape(text[last:start]))
        out.append(f"<mark>{html.escape(text[start:end])}</mark>")
        last = end
    out.append(html.escape(text[last:]))
    return "".join(out).replace("\n", "<br>").replace("$", "&#36;")


def cards(items):
    body = "".join(f'<div class="card"><b>{t}</b><span>{d}</span></div>' for t, d in items)
    st.markdown(f'<div class="cards">{body}</div>', unsafe_allow_html=True)


st.markdown("""
<div class="nav"><span class="logo">🛡️ OfferShield</span><span class="live">● Instant offer check</span></div>
<div class="split">
  <div class="hero">
    <span class="badge">For students and freshers</span>
    <h1>Don't let a fake offer fool you.</h1>
    <p>Paste any job or internship message. See the warning signs before you pay or share your details.</p>
  </div>
  <div class="phone"><div class="beam"></div>
    <div class="bubble">🎉 You are selected! No interview needed.</div>
    <div class="bubble">💰 Earn Rs. 40,000 a month from home.</div>
    <div class="bubble">⏳ Pay Rs. 999 fee today.</div>
    <div class="verdict">⚠ HIGH RISK</div>
  </div>
</div>
""", unsafe_allow_html=True)

checker, library, game = st.tabs(["🔍 Scan an offer", "📚 Scam types", "🎮 Spot the scam"])
with checker:
    st.write("**Try an example**")
    for column, (label, value) in zip(st.columns(3), EXAMPLES.items()):
        column.button(label, on_click=use_example, args=(value,))

    text = st.text_area("Paste the job or internship message", height=170, key="offer",
                        placeholder="Paste the message from email, WhatsApp or Telegram here...")

    if st.button("🔍 Check this offer", type="primary"):
        if not text.strip():
            st.warning("Please paste a message first.")
        else:
            bar = st.progress(0, "Scanning the message...")
            for step in range(1, 101, 4):
                time.sleep(0.02)
                bar.progress(step, "Scanning the message...")
            bar.empty()
            level, score, reasons, spans = analyse(text)
            colour, advice = {
                "High": ("#ff5d6c", "Do not pay or share anything. Verify this offer first."),
                "Medium": ("#ffb547", "Be careful. Confirm the details with the company."),
                "Low": ("#3ddc97", "No common warning signs found. This does not prove it is genuine."),
            }[level]
            st.markdown(
                f'<div class="result" style="--c:{colour};--v:{score}"><div class="ring"><div>{score}</div></div>'
                f'<div style="flex:1;min-width:200px"><h2>{level} risk</h2><p>{advice}</p></div></div>',
                unsafe_allow_html=True,
            )
            if reasons:
                st.subheader("Warning signs")
                st.markdown("".join(f'<div class="sign">{r}</div>' for r in reasons), unsafe_allow_html=True)
                st.subheader("Suspicious parts")
                st.markdown(f'<div class="message">{highlight(text, spans)}</div>', unsafe_allow_html=True)
            st.subheader("What to do next")
            cards([("🔎 Verify", "Confirm the opening on the company's official website."),
                   ("🔒 Protect", "Do not pay or share OTP, Aadhaar or bank details."),
                   ("📞 Report", "Lost money? Call 1930 and report at cybercrime.gov.in.")])
            report = f"OfferShield report\n\nRisk: {level} ({score}/100)\n" + "".join(f"- {r}\n" for r in reasons) + f"\nMessage checked:\n{text}\n"
            st.download_button("⬇️ Download report", report, "offer_report.txt")
    else:
        st.subheader("How it works")
        cards([("1. Paste", "Copy the offer message into the box."),
               ("2. Check", "The app looks for common scam warning signs."),
               ("3. Decide", "See the risk level, the reasons and what to do.")])


with library:
    st.subheader("Know the tricks")
    cards([("💸 Fee scam", "Asks for a registration, training or security fee."),
           ("🪪 Identity theft", "Asks for Aadhaar, PAN, OTP or bank details early."),
           ("📱 Easy task job", "Promises daily money for likes, ratings or typing."),
           ("📨 Instant offer", "Says you are selected without any interview."),
           ("📧 Fake recruiter", "Writes from a free email while naming a big company."),
           ("🔗 Link trap", "Sends a shortened link to an unknown form.")])

with game:
    st.subheader("Can you spot the scam?")
    QUIZ = [("Your interview is on Monday. Details are on our careers page.", "Genuine-looking"),
            ("Pay Rs. 500 for your joining kit to start work.", "Scam sign"),
            ("Share the OTP you received so we can verify your application.", "Scam sign")]
    for number, (question, answer) in enumerate(QUIZ, 1):
        choice = st.radio(f"{number}. {question}", ["Genuine-looking", "Scam sign"], index=None, key=f"q{number}")
        if choice == answer:
            st.success("Correct!")
        elif choice:
            st.error(f"Not quite. The answer is: {answer}")

st.markdown('<div class="foot">Built by Jyothsna Allaka, Aditya University. A Low rating does not guarantee safety.</div>',
            unsafe_allow_html=True)
