import streamlit as st
from datetime import date
from hotel_app.db import (
    init_db, get_rooms, search_available_rooms, create_booking,
    find_booking, cancel_booking
)
from hotel_app.chat import answer_faq

st.set_page_config(
    page_title="Grand Horizon Hotel | Guest Concierge",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed"
)
init_db()

# ---------- Visual theme ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');
:root { --navy:#0b1930; --navy2:#142846; --gold:#c9a45c; --cream:#f7f3eb; --ink:#17243a; }
.stApp { background: #0b1930; font-family:'DM Sans',sans-serif; }
header[data-testid="stHeader"] { background:transparent; }
.block-container { max-width: 1180px; padding-top: 1.2rem; padding-bottom: 3rem; }
.brandbar { display:flex; align-items:center; justify-content:space-between; padding:12px 4px 20px; color:#f8f2e7; border-bottom:1px solid rgba(201,164,92,.25); margin-bottom:26px; }
.brand { font-family:'Playfair Display',serif; font-size:22px; letter-spacing:.4px; color:#f7f0e3; }
.brand small { display:block; font:10px 'DM Sans',sans-serif; letter-spacing:3px; color:#c9a45c; text-transform:uppercase; margin-top:3px; }
.pill { display:inline-block; border:1px solid rgba(201,164,92,.55); border-radius:30px; color:#e6c982; padding:7px 13px; font-size:11px; letter-spacing:1px; text-transform:uppercase; }
.hero { background:linear-gradient(120deg,rgba(9,22,42,.97),rgba(24,47,78,.94)); border:1px solid rgba(201,164,92,.24); border-radius:22px; padding:35px 38px; color:#f8f2e7; margin-bottom:22px; box-shadow:0 20px 60px rgba(0,0,0,.2); }
.eyebrow { color:#c9a45c; text-transform:uppercase; letter-spacing:3px; font-size:10px; font-weight:700; }
.hero h1 { font-family:'Playfair Display',serif; font-size:38px; line-height:1.16; margin:12px 0 10px; color:#fff9ef; }
.hero p { color:#c7d0dc; max-width:660px; font-size:14px; line-height:1.7; }
.stat { background:#122541; border:1px solid rgba(201,164,92,.18); border-radius:14px; padding:15px; color:#f6efdf; }
.stat b { display:block; font:22px 'Playfair Display',serif; color:#e3c27c; }
.stat span { font-size:10px; text-transform:uppercase; letter-spacing:1.4px; color:#aebacc; }
.panel { background:#f8f5ee; border-radius:20px; padding:22px; color:#17243a; border:1px solid #e9e0d0; }
.panel h3 { font-family:'Playfair Display',serif; color:#17243a; margin:0 0 6px; }
.panel-sub { color:#718096; font-size:12px; margin-bottom:15px; }
.chat-shell { background:#f8f5ee; border-radius:20px; padding:18px; border:1px solid #e9e0d0; }
.chat-title { display:flex; align-items:center; gap:10px; padding:0 0 13px; border-bottom:1px solid #e6dfd2; margin-bottom:14px; color:#17243a; }
.avatar { width:36px; height:36px; border-radius:50%; background:#142846; color:#e3c27c; display:flex; align-items:center; justify-content:center; font-size:17px; }
.chat-title strong { display:block; font-size:13px; }
.chat-title small { color:#718096; font-size:10px; }
div[data-testid="stChatMessage"] { background:transparent; border:0; padding:6px 0; }
div[data-testid="stChatMessage"] p { font-size:13px; line-height:1.6; color:#26364d; }
div[data-testid="stChatInput"] { border:1px solid #d9d0c0; border-radius:14px; background:#fff; }
.stButton>button { border-radius:10px; border:1px solid #d9cfbd; background:#fffdf8; color:#17243a; font-size:12px; min-height:42px; }
.stButton>button:hover { border-color:#c9a45c; color:#142846; background:#f6efdf; }
.primary .stButton>button { background:#142846; color:#fff7e8; border:1px solid #c9a45c; }
div[data-testid="stMetric"] { background:#122541; padding:12px; border-radius:12px; border:1px solid rgba(201,164,92,.18); }
div[data-testid="stMetric"] label { color:#b7c2d1 !important; }
div[data-testid="stMetric"] [data-testid="stMetricValue"] { color:#e3c27c !important; }
label, .stMarkdown, p { color:inherit; }
footer {visibility:hidden;}
#MainMenu {visibility:hidden;}
</style>
""", unsafe_allow_html=True)

# ---------- Session state ----------
if "messages" not in st.session_state:
    st.session_state.messages = [{
        "role":"assistant",
        "content":"Welcome to Grand Horizon Hotel. I'm your virtual guest concierge. I can help you explore our rooms, check availability, make a reservation or answer questions about the hotel. How may I assist you today?"
    }]
if "flow" not in st.session_state:
    st.session_state.flow = None
if "booking" not in st.session_state:
    st.session_state.booking = {}

def bot(text):
    st.session_state.messages.append({"role":"assistant","content":text})

def start_booking():
    st.session_state.flow = "room_type"
    st.session_state.booking = {}
    bot("Certainly. Let's arrange your stay. Which room would you prefer: **Standard, Deluxe, Premium or Suite?**")

def process(text):
    text = text.strip()
    low = text.lower()
    flow = st.session_state.flow
    data = st.session_state.booking

    if low in {"restart", "start over", "reset"}:
        st.session_state.flow = None
        st.session_state.booking = {}
        bot("I've reset the current request. What would you like help with?")
        return

    if flow == "room_type":
        choice = next((x for x in ["standard","deluxe","premium","suite"] if x in low), None)
        if not choice:
            bot("Please choose one of these room categories: Standard, Deluxe, Premium or Suite.")
            return
        data["room_type"] = choice.title()
        st.session_state.flow = "checkin"
        bot("Wonderful choice. What is your **check-in date**? Please enter it as YYYY-MM-DD.")
        return

    if flow in ("checkin","checkout"):
        try:
            value = date.fromisoformat(text)
        except ValueError:
            bot("Please enter the date in YYYY-MM-DD format, for example `2027-01-20`.")
            return
        if flow == "checkin":
            if value < date.today():
                bot("That date is in the past. Please enter a future check-in date.")
                return
            data["checkin"] = value
            st.session_state.flow = "checkout"
            bot("Thank you. What is your **check-out date**?")
            return
        if value <= data["checkin"]:
            bot("Check-out must be after check-in. Please enter a later date.")
            return
        data["checkout"] = value
        available = search_available_rooms(data["room_type"], data["checkin"], data["checkout"])
        if not available:
            st.session_state.flow = None
            bot(f"I'm sorry, we don't have a {data['room_type']} room available for those dates. You can restart and try another room category or dates.")
            return
        data["room_id"] = available[0]["id"]
        data["room_number"] = available[0]["room_number"]
        data["nightly_rate"] = available[0]["nightly_rate"]
        data["nights"] = (data["checkout"] - data["checkin"]).days
        data["total"] = data["nights"] * data["nightly_rate"]
        st.session_state.flow = "guest_name"
        bot(
            f"Good news — a **{data['room_type']} Room** is available.\n\n"
            f"Your estimated room total is **₹{data['total']:,.0f}** "
            f"({data['nights']} night(s) × ₹{data['nightly_rate']:,.0f}), before applicable taxes.\n\n"
            "May I have the guest's **full name**?"
        )
        return

    if flow == "guest_name":
        if len(text) < 2:
            bot("Please enter the guest's full name.")
            return
        data["guest_name"] = text
        st.session_state.flow = "guest_email"
        bot("Thank you. What email address should we attach to this reservation?")
        return

    if flow == "guest_email":
        if "@" not in text or "." not in text.split("@")[-1]:
            bot("Please enter a valid email address.")
            return
        data["guest_email"] = text.lower()
        st.session_state.flow = "guest_count"
        bot("How many guests will be staying? Please enter a number from 1 to 4.")
        return

    if flow == "guest_count":
        try:
            count = int(text)
            if count < 1 or count > 4:
                raise ValueError
        except ValueError:
            bot("Please enter a whole number between 1 and 4.")
            return
        data["guest_count"] = count
        try:
            result = create_booking(data)
        except RuntimeError:
            st.session_state.flow = None
            st.session_state.booking = {}
            bot("I'm sorry, that room was just reserved by another guest. Please start a new booking so I can check availability again.")
            return
        st.session_state.flow = None
        st.session_state.booking = {}
        bot(
            "✨ **Your reservation is confirmed!**\n\n"
            f"**Booking reference:** `{result['reference']}`\n\n"
            f"Guest: {result['guest_name']}\n\n"
            f"Room: {result['room_type']} · Room {result['room_number']}\n\n"
            f"Stay: {result['checkin']} to {result['checkout']}\n\n"
            f"Guests: {result['guest_count']}\n\n"
            f"Estimated total: **₹{result['total_amount']:,.0f}**\n\n"
            "Please keep your booking reference safe. This demonstration does not process payments or send email confirmations."
        )
        return

    if any(word in low for word in ["book a room","make a booking","reserve a room","book room","reservation"]):
        start_booking()
    elif "room" in low and any(word in low for word in ["price","rate","cost","type"]):
        bot("Our room categories and demo rates per night are:\n\n• Standard — ₹2,000\n• Deluxe — ₹3,000\n• Premium — ₹4,500\n• Suite — ₹7,000\n\nRates are before applicable taxes. Would you like to make a reservation?")
    elif any(word in low for word in ["availability","available","vacant"]):
        bot("I can check live availability for your dates. Please say **Book a room** and I'll guide you through the details.")
    elif any(word in low for word in ["my booking","find booking","booking status"]):
        bot("You can securely look up a reservation in the **My Reservation** section below using your booking reference and the email address supplied when booking.")
    elif "cancel" in low:
        bot("To request cancellation, use the **My Reservation** section below. You'll need your booking reference and booking email. This demo cancels confirmed reservations immediately.")
    else:
        bot(answer_faq(text))

def send_prompt(value):
    st.session_state.messages.append({"role":"user","content":value})
    process(value)

# ---------- Header / hero ----------
st.markdown("""
<div class="brandbar">
  <div class="brand">✦ GRAND HORIZON HOTEL <small>HYDERABAD · YOUR STAY, ELEVATED</small></div>
  <div class="pill">Guest concierge · Online</div>
</div>
<div class="hero">
  <div class="eyebrow">A warmer welcome awaits</div>
  <h1>How may we make<br>your stay exceptional?</h1>
  <p>From choosing the perfect room to arranging your reservation, your personal hotel assistant is here to make every step effortless.</p>
</div>
""", unsafe_allow_html=True)

rooms = get_rooms()
room_types = {}
for room in rooms:
    room_types.setdefault(room["room_type"], {"rate":room["nightly_rate"],"count":0})
    room_types[room["room_type"]]["count"] += 1

m1,m2,m3,m4 = st.columns(4)
for col, (label,value,caption) in zip(
    [m1,m2,m3,m4],
    [("Rooms","15","Thoughtfully appointed"),("Room categories","04","Find your perfect fit"),("Check-in","12 PM","A relaxed arrival"),("Guest Wi-Fi","Free","Stay connected")]
):
    with col:
        st.markdown(f'<div class="stat"><b>{value}</b><span>{label} · {caption}</span></div>', unsafe_allow_html=True)

st.write("")
left, right = st.columns([1.55,1], gap="large")

with left:
    st.markdown('<div class="chat-shell">', unsafe_allow_html=True)
    st.markdown("""
    <div class="chat-title">
      <div class="avatar">✦</div>
      <div><strong>Grand Horizon Guest Concierge</strong><small>Typically replies instantly · Virtual assistant</small></div>
    </div>
    """, unsafe_allow_html=True)
    for item in st.session_state.messages:
        with st.chat_message(item["role"], avatar=":material/concierge:" if item["role"]=="assistant" else ":material/person:"):
            st.markdown(item["content"])
    prompt = st.chat_input("Write a message to your hotel concierge...")
    if prompt:
        send_prompt(prompt)
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

with right:
    st.markdown('<div class="panel"><h3>How can we help?</h3><div class="panel-sub">Choose a service to get started, or simply ask a question.</div></div>', unsafe_allow_html=True)
    actions = [
        ("🛏️  Book a room","book a room"),
        ("🔎  Room rates & types","What room types and prices do you offer?"),
        ("📅  Check availability","Check room availability"),
        ("🕰️  Check-in & check-out","What are your check-in and check-out times?"),
        ("🍽️  Hotel facilities","Tell me about hotel facilities and services"),
        ("📋  My reservation","How can I find my booking?"),
        ("❌  Cancellation","How do I cancel my reservation?"),
        ("📍  Hotel location","Where is the hotel located?")
    ]
    for i in range(0,len(actions),2):
        c1,c2 = st.columns(2)
        for col, item in zip((c1,c2),actions[i:i+2]):
            with col:
                if st.button(item[0], key=f"action_{i}_{item[0]}", use_container_width=True):
                    send_prompt(item[1])
                    st.rerun()

st.write("")
st.markdown('<div class="panel"><h3>Our rooms</h3><div class="panel-sub">Choose a room category that suits your stay. Rates shown are demo rates per night, before applicable taxes.</div></div>', unsafe_allow_html=True)
cols = st.columns(4)
descriptions = {
    "Standard":"A comfortable retreat for a restful stay.",
    "Deluxe":"Extra space and thoughtful comforts.",
    "Premium":"Elevated comfort for a special visit.",
    "Suite":"Generous space for an indulgent stay."
}
for col, (name, info) in zip(cols, room_types.items()):
    with col:
        st.markdown(f"""
        <div class="panel" style="height:155px;margin-top:10px">
          <div class="eyebrow">{name} collection</div>
          <h3 style="margin-top:8px">₹{info['rate']:,.0f}<span style="font:11px 'DM Sans';color:#718096"> / night</span></h3>
          <div style="font-size:11px;color:#718096">{descriptions.get(name,'Comfort for your stay')}</div>
          <div style="font-size:10px;color:#9a8255;margin-top:10px">{info['count']} rooms in this category</div>
        </div>
        """, unsafe_allow_html=True)

st.write("")
with st.expander("My Reservation · Look up or cancel a booking"):
    st.caption("Enter the booking reference and the email address used at reservation.")
    c1,c2 = st.columns(2)
    with c1:
        ref = st.text_input("Booking reference", placeholder="HH-XXXXXXX", key="ref").strip().upper()
    with c2:
        email = st.text_input("Booking email", placeholder="you@example.com", key="email").strip().lower()
    if st.button("Find my reservation", type="primary"):
        booking = find_booking(ref,email)
        if booking:
            st.session_state.found_booking = booking
        else:
            st.session_state.found_booking = None
            st.error("We couldn't find a reservation matching those details.")
    found = st.session_state.get("found_booking")
    if found:
        st.success(f"Reservation {found['reference']} · {found['status']}")
        st.write(f"**Guest:** {found['guest_name']}  |  **Room:** {found['room_type']} ({found['room_number']})")
        st.write(f"**Stay:** {found['checkin']} → {found['checkout']}  |  **Guests:** {found['guest_count']}")
        st.write(f"**Estimated total:** ₹{found['total_amount']:,.0f}")
        if found["status"] == "CONFIRMED":
            if st.button("Cancel this reservation"):
                cancel_booking(found["id"])
                st.session_state.found_booking = None
                st.success("Your demo reservation has been cancelled.")
                st.rerun()

st.markdown("""
<div style="text-align:center;color:#8391a4;font-size:10px;padding:30px 0 5px;border-top:1px solid rgba(201,164,92,.2);margin-top:28px">
  GRAND HORIZON HOTEL · HYDERABAD · DEMONSTRATION EXPERIENCE<br>
  Fictional hotel data · No real payments or email confirmations
</div>
""", unsafe_allow_html=True)
