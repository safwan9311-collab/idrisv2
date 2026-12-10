import random
import html
import streamlit as st
import streamlit.components.v1 as components

# ------------------------------------------------------------
# LITTLE NUMBER ADVENTURE | Streamlit learning game for age 3+
# ------------------------------------------------------------
st.set_page_config(
    page_title="Little Number Adventure",
    page_icon="🔢",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Friendly, high-contrast interface
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@500;700;800;900&display=swap');
    html, body, [class*="css"] { font-family: 'Nunito', sans-serif; }
    .stApp {
        background: linear-gradient(180deg, #fff8e8 0%, #f0f8ff 58%, #f7f0ff 100%);
    }
    .main .block-container { max-width: 850px; padding-top: 1.2rem; }
    h1, h2, h3, p { text-align: center; }
    .hero {
        background: linear-gradient(120deg, #ffcf70, #ff9eb5);
        border: 4px solid white; border-radius: 28px; padding: 18px 12px;
        text-align: center; box-shadow: 0 6px 16px #5d4b3518;
    }
    .hero-title { color: #55356f; font-size: 2rem; font-weight: 900; margin: 0; }
    .hero-sub { color: #55356f; font-size: 1rem; font-weight: 800; margin: 3px 0 0; }
    .stat {
        background: white; border: 3px solid #ffffff; border-radius: 18px;
        padding: 10px 5px; text-align: center; box-shadow: 0 3px 10px #0000000c;
    }
    .stat-number { font-size: 1.55rem; font-weight: 900; color: #5c4a86; }
    .stat-label { font-size: .8rem; color: #746b83; font-weight: 800; }
    .panel {
        background: white; border: 3px solid #fff; border-radius: 25px;
        padding: 18px 14px; box-shadow: 0 5px 16px #0000000d; text-align: center;
    }
    .instruction { color: #51466a; font-size: 1.25rem; font-weight: 900; }
    .big-number { font-size: 5rem; line-height: 1.1; font-weight: 900; color: #7755c8; }
    .objects { font-size: 2.7rem; line-height: 1.55; letter-spacing: 5px; overflow-wrap: anywhere; }
    .stButton > button {
        min-height: 74px; border-radius: 20px; border: 3px solid white;
        background: #ffffff; color: #51466a; font-size: 1.8rem;
        font-weight: 900; box-shadow: 0 4px 10px #00000012;
    }
    .stButton > button:hover { border-color: #ffbf69; color: #6545b5; }
    div[data-testid="stProgressBar"] > div > div { background: #8c70e8; }
    .tiny-note { text-align:center; color:#746b83; font-size:.85rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

ANIMALS = ["🐻", "🐰", "🐱", "🐸", "🐼", "🦊", "🐥", "🐵", "🐷", "🦁"]
MODES = {
    "Kira objek": "count",
    "Kenal nombor": "identify",
    "Nombor hilang": "missing",
    "Lebih atau kurang": "compare",
}

def init_state():
    defaults = {
        "score": 0,
        "stars": 0,
        "round": 1,
        "correct": 0,
        "attempts": 0,
        "streak": 0,
        "best_streak": 0,
        "level": 1,
        "mode": "count",
        "question": None,
        "feedback": "",
        "answered": False,
        "last_answer": None,
        "show_parent": False,
        "history": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

def make_options(answer, low=1, high=10):
    pool = [n for n in range(low, high + 1) if n != answer]
    picks = random.sample(pool, min(3, len(pool))) + [answer]
    random.shuffle(picks)
    return picks

def create_question(mode, level):
    max_n = min(5 + (level - 1) * 2, 10)
    n = random.randint(1, max_n)
    animal = random.choice(ANIMALS)

    if mode == "count":
        return {
            "mode": mode, "number": n, "animal": animal,
            "prompt": "Ada berapa haiwan? Kira satu-satu!",
            "options": make_options(n, 1, max_n),
            "answer": n,
        }
    if mode == "identify":
        return {
            "mode": mode, "number": n, "animal": animal,
            "prompt": "Cari nombor yang betul!",
            "options": make_options(n, 1, max_n),
            "answer": n,
        }
    if mode == "missing":
        start = random.randint(1, max(1, max_n - 3))
        sequence = list(range(start, start + 4))
        missing_index = random.randint(1, 2)
        answer = sequence[missing_index]
        shown = sequence.copy()
        shown[missing_index] = "❓"
        return {
            "mode": mode, "number": answer, "sequence": shown,
            "prompt": "Nombor apa yang hilang?",
            "options": make_options(answer, 1, max_n),
            "answer": answer,
        }
    # Compare: child chooses which side has more objects
    left = random.randint(1, max_n)
    right = random.randint(1, max_n)
    while left == right:
        right = random.randint(1, max_n)
    return {
        "mode": mode, "left": left, "right": right,
        "animal": animal,
        "prompt": "Kumpulan mana lebih banyak?",
        "answer": "left" if left > right else "right",
        "options": ["left", "right"],
    }

def next_question():
    st.session_state.question = create_question(
        st.session_state.mode, st.session_state.level
    )
    st.session_state.feedback = ""
    st.session_state.answered = False
    st.session_state.last_answer = None

def choose_answer(choice):
    if st.session_state.answered:
        return
    q = st.session_state.question
    st.session_state.attempts += 1
    st.session_state.last_answer = choice
    if choice == q["answer"]:
        st.session_state.correct += 1
        st.session_state.score += 10
        st.session_state.stars += 1
        st.session_state.streak += 1
        st.session_state.best_streak = max(
            st.session_state.best_streak, st.session_state.streak
        )
        st.session_state.feedback = random.choice([
            "🎉 Hebat! Jawapan betul!",
            "🌟 Pandainya! Tepuk tangan!",
            "🥳 Yeay! Kamu berjaya!",
            "👏 Bagus sangat! Teruskan!",
        ])
        st.session_state.answered = True
        st.session_state.history.append(True)
        if st.session_state.correct > 0 and st.session_state.correct % 5 == 0:
            st.session_state.level = min(5, st.session_state.level + 1)
    else:
        st.session_state.streak = 0
        st.session_state.feedback = "😊 Tak mengapa. Cuba sekali lagi!"
        st.session_state.history.append(False)

init_state()

# Header
st.markdown(
    """
    <div class="hero">
      <div style="font-size:2.7rem">🚀 🪐 🌈</div>
      <div class="hero-title">LITTLE NUMBER ADVENTURE</div>
      <div class="hero-sub">Jom belajar nombor sambil bermain!</div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.write("")
a, b, c, d = st.columns(4)
for col, number, label in [
    (a, st.session_state.score, "MATA"),
    (b, st.session_state.stars, "BINTANG ⭐"),
    (c, st.session_state.level, "LEVEL"),
    (d, st.session_state.streak, "STREAK 🔥"),
]:
    with col:
        st.markdown(
            f'<div class="stat"><div class="stat-number">{number}</div>'
            f'<div class="stat-label">{label}</div></div>',
            unsafe_allow_html=True,
        )

st.write("")
st.progress(min(st.session_state.correct % 5 / 5, 1.0))
st.caption(f"🌱 {st.session_state.correct % 5} daripada 5 jawapan betul untuk naik level seterusnya")

# Game mode selection
mode_label = st.selectbox(
    "Pilih permainan",
    list(MODES.keys()),
    index=list(MODES.values()).index(st.session_state.mode),
)
new_mode = MODES[mode_label]
if new_mode != st.session_state.mode:
    st.session_state.mode = new_mode
    next_question()
    st.rerun()

if st.session_state.question is None:
    next_question()

q = st.session_state.question
st.write("")
st.markdown(
    f'<div class="panel"><div class="instruction">{q["prompt"]}</div></div>',
    unsafe_allow_html=True,
)
st.write("")

# Browser text-to-speech: child can tap to hear the instruction.
speech_text = q["prompt"]
if q["mode"] == "count":
    speech_text = "Mari kira haiwan. Ada berapa?"
elif q["mode"] == "identify":
    speech_text = "Cari nombor yang betul."
elif q["mode"] == "missing":
    speech_text = "Nombor apa yang hilang?"
elif q["mode"] == "compare":
    speech_text = "Kumpulan mana lebih banyak?"
safe_speech = html.escape(speech_text, quote=True)
components.html(
    f"""
    <div style="text-align:center">
      <button onclick="speakPrompt()" style="
        background:#ffffff;border:3px solid #e8dcff;border-radius:18px;
        padding:12px 22px;font-size:18px;font-weight:800;color:#6545a5;
        cursor:pointer;">🔊 Dengar arahan</button>
    </div>
    <script>
      function speakPrompt() {{
        if ('speechSynthesis' in window) {{
          window.speechSynthesis.cancel();
          const msg = new SpeechSynthesisUtterance("{safe_speech}");
          msg.lang = 'ms-MY';
          msg.rate = 0.8;
          window.speechSynthesis.speak(msg);
        }}
      }}
    </script>
    """,
    height=62,
)

# Question visuals and answers
if q["mode"] == "count":
    st.markdown(
        f'<div class="panel"><div class="objects">'
        f'{" ".join([q["animal"]] * q["number"])}</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<p class="tiny-note">Kira gambar di atas 👆</p>', unsafe_allow_html=True)

elif q["mode"] == "identify":
    st.markdown(
        f'<div class="panel"><div style="font-size:3rem">{q["animal"]}</div>'
        f'<div class="big-number">{q["number"]}</div>'
        f'<div style="font-size:1rem;font-weight:800;color:#746b83">Ini nombor apa?</div></div>',
        unsafe_allow_html=True,
    )

elif q["mode"] == "missing":
    seq = "　　".join(str(x) for x in q["sequence"])
    st.markdown(
        f'<div class="panel"><div style="font-size:2.6rem;font-weight:900;'
        f'color:#7658bc">{seq}</div></div>',
        unsafe_allow_html=True,
    )

elif q["mode"] == "compare":
    left, right = st.columns(2)
    with left:
        st.markdown(
            f'<div class="panel"><div style="font-size:2rem">A</div>'
            f'<div class="objects">{" ".join([q["animal"]] * q["left"])}</div>'
            f'<div style="font-weight:900;font-size:1.2rem">KIRI</div></div>',
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            f'<div class="panel"><div style="font-size:2rem">B</div>'
            f'<div class="objects">{" ".join([q["animal"]] * q["right"])}</div>'
            f'<div style="font-weight:900;font-size:1.2rem">KANAN</div></div>',
            unsafe_allow_html=True,
        )

st.write("")
st.markdown("### 👇 Pilih jawapan")

if q["mode"] == "compare":
    left_col, right_col = st.columns(2)
    for col, choice, label in [
        (left_col, "left", "A  KIRI"),
        (right_col, "right", "B  KANAN"),
    ]:
        with col:
            if st.button(label, key=f'answer_{st.session_state.round}_{choice}',
                         disabled=st.session_state.answered, use_container_width=True):
                choose_answer(choice)
                st.rerun()
else:
    answer_cols = st.columns(2)
    for i, option in enumerate(q["options"]):
        with answer_cols[i % 2]:
            if st.button(
                str(option),
                key=f'answer_{st.session_state.round}_{q["mode"]}_{i}',
                disabled=st.session_state.answered,
                use_container_width=True,
            ):
                choose_answer(option)
                st.rerun()

if st.session_state.feedback:
    st.markdown(
        f'<div class="panel"><div style="font-size:1.4rem;font-weight:900;'
        f'color:#6545a5">{st.session_state.feedback}</div></div>',
        unsafe_allow_html=True,
    )
    if st.session_state.answered:
        st.balloons()
        if st.button("➡️ SOALAN SETERUSNYA", type="primary", use_container_width=True):
            st.session_state.round += 1
            next_question()
            st.rerun()

st.write("")
with st.expander("👨‍👩‍👧 Ruang ibu ayah – laporan pembelajaran"):
    st.write("Ringkasan sesi permainan")
    accuracy = (
        round(st.session_state.correct / st.session_state.attempts * 100)
        if st.session_state.attempts else 0
    )
    x1, x2, x3 = st.columns(3)
    x1.metric("Jawapan betul", st.session_state.correct)
    x2.metric("Jumlah cubaan", st.session_state.attempts)
    x3.metric("Ketepatan", f"{accuracy}%")
    st.metric("Streak terbaik", st.session_state.best_streak)
    st.caption("Level meningkat setiap 5 jawapan betul. Progress ini disimpan sepanjang sesi Streamlit dibuka.")
    if st.button("Reset semua progress", type="secondary"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

st.markdown(
    '<p class="tiny-note">💛 Main bersama ibu ayah. Belajar perlahan-lahan, '
    'beri pujian dan rehat apabila anak penat.</p>',
    unsafe_allow_html=True,
)
