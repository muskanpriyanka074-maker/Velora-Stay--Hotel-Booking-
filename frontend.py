
import streamlit as st
import pandas as pd
import requests
from datetime import date, timedelta

# ==========================================
# AURELIA GRAND HOTEL
# Premium Hotel Management System
# ==========================================

st.set_page_config(
    page_title="Velora Stay Hotel",
    page_icon="🏨",
    layout="wide"
)

API = "http://127.0.0.1:8000"

# ==========================================
# SAMPLE ROOM DATA
# ==========================================

ROOMS = [
    {
        "id": 1,
        "number": "101",
        "name": "Deluxe King Room",
        "price": 5200,
        "capacity": 2,
        "status": "Available",
        "image": "https://images.unsplash.com/photo-1611892440504-42a792e24d32?w=1000",
        "amenities": "King Bed • Wi-Fi • Smart TV • City View"
    },
    {
        "id": 2,
        "number": "102",
        "name": "Executive Suite",
        "price": 8900,
        "capacity": 3,
        "status": "Occupied",
        "image": "https://images.unsplash.com/photo-1590490360182-c33d57733427?w=1000",
        "amenities": "King Bed • Lounge • Bathtub • Breakfast"
    },
    {
        "id": 3,
        "number": "103",
        "name": "Premium Twin Room",
        "price": 4600,
        "capacity": 2,
        "status": "Available",
        "image": "https://images.unsplash.com/photo-1611892440504-42a792e24d32?w=1000",
        "amenities": "Twin Beds • Garden View • Wi-Fi"
    },
    {
        "id": 4,
        "number": "201",
        "name": "Luxury Deluxe Room",
        "price": 5600,
        "capacity": 2,
        "status": "Occupied",
        "image": "https://images.unsplash.com/photo-1566665797739-1674de7a421a?w=1000",
        "amenities": "Balcony • King Bed • Smart TV"
    },
    {
        "id": 5,
        "number": "202",
        "name": "Presidential Suite",
        "price": 15500,
        "capacity": 4,
        "status": "Maintenance",
        "image": "https://images.unsplash.com/photo-1613977257363-707ba9348227?w=1000",
        "amenities": "Private Lounge • Jacuzzi • Dining"
    },
    {
        "id": 6,
        "number": "203",
        "name": "Family Room",
        "price": 7200,
        "capacity": 4,
        "status": "Available",
        "image": "https://images.unsplash.com/photo-1566665797739-1674de7a421a?w=1000",
        "amenities": "Queen Beds • Garden View • Wi-Fi"
    }
]

if "rooms" not in st.session_state:
    st.session_state.rooms = ROOMS.copy()

if "reservations" not in st.session_state:
    st.session_state.reservations = []

# Housekeeping tasks are maintained separately from room occupancy.
if "housekeeping" not in st.session_state:
    st.session_state.housekeeping = {
        str(room["number"]): {
            "status": "Ready" if room["status"] == "Available" else (
                "Cleaning Required" if room["status"] == "Occupied" else "Maintenance Hold"
            ),
            "assigned_to": "Unassigned",
            "last_updated": str(date.today()),
            "notes": ""
        }
        for room in st.session_state.rooms
    }

# ==========================================
# PREMIUM CSS DESIGN
# ==========================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

.stApp {
    background: #f5f6f8;
    font-family: 'DM Sans', sans-serif;
}

.block-container {
    max-width: 1550px;
    padding-top: 0.8rem !important;
    padding-bottom: 3rem;
}

/* Hide Streamlit's empty top chrome and left sidebar */
[data-testid="stSidebar"] { display: none; }
header[data-testid="stHeader"] {
    height: 0 !important;
    min-height: 0 !important;
    background: transparent !important;
}
[data-testid="stToolbar"] { display: none !important; }
[data-testid="stDecoration"] { display: none !important; }
[data-testid="stAppViewBlockContainer"] { padding-top: 1rem !important; }

h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: #18334f !important;
}

.top-brand {
    font-family: 'Playfair Display', serif;
    color: #17334f;
    font-size: 25px;
    font-weight: 700;
    letter-spacing: 1px;
    line-height: 1.15;
}
.brand-sub {
    color: #b9955b;
    font-size: 10px;
    letter-spacing: 3px;
    font-weight: 700;
    margin-top: 3px;
}
.st-key-hotel_navbar {
    background: #ffffff;
    border: 1px solid #e6e9ed;
    border-radius: 14px;
    padding: 8px 14px;
    margin: 10px 0 18px 0;
    box-shadow: 0 4px 18px rgba(20,43,69,.045);
}
.st-key-hotel_navbar div.stButton > button {
    min-height: 43px;
    padding: 0 8px;
    font-size: 12px;
    font-weight: 600;
    white-space: nowrap;
    border-radius: 8px;
    border: 1px solid transparent;
    background: transparent;
    color: #687789;
    box-shadow: none;
    transition: background .15s ease, color .15s ease;
}
.st-key-hotel_navbar div.stButton > button:hover {
    background: #f3f5f7;
    color: #18334f;
    border-color: #edf0f3;
}
.st-key-hotel_navbar div.stButton > button[kind="primary"] {
    background: #18334f;
    color: #ffffff;
    border-color: #18334f;
    box-shadow: 0 2px 7px rgba(24,51,79,.13);
}
.st-key-hotel_navbar [data-testid="stHorizontalBlock"] {
    align-items: center;
}

[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e6e9ed;
    border-radius: 12px;
    padding: 18px;
    box-shadow: 0 3px 12px rgba(0,0,0,.03);
}

[data-testid="stMetricLabel"] {
    color: #778391;
}

[data-testid="stMetricValue"] {
    color: #18334f;
    font-weight: 700;
}

div.stButton > button {
    border-radius: 8px;
    min-height: 42px;
    font-weight: 600;
    border: 1px solid #dce1e6;
}

div.stButton > button[kind="primary"] {
    background: #18334f;
    color: white;
    border: none;
}
.nav-shell div.stButton > button {
    min-height: 40px;
    padding: 0 8px;
    font-size: 12px;
    white-space: nowrap;
    border-radius: 8px;
}
.nav-shell div.stButton > button:not([kind="primary"]) {
    background: #f5f6f8;
    border-color: #edf0f3;
    color: #526174;
}

.room-card {
    background: white;
    border-radius: 13px;
    border: 1px solid #e5e8ec;
    overflow: hidden;
    margin-bottom: 12px;
}

.room-card img {
    width: 100%;
    height: 190px;
    object-fit: cover;
}

/* Housekeeping room thumbnails */
[data-testid="stImage"] img {
    border-radius: 10px;
    object-fit: cover;
    max-height: 155px;
}

.room-content {
    padding: 15px;
}

.room-title {
    color: #18334f;
    font-size: 18px;
    font-weight: 700;
}

.room-price {
    color: #18334f;
    font-size: 22px;
    font-weight: 700;
}

.room-info {
    color: #84909d;
    font-size: 12px;
}

.status {
    display: inline-block;
    padding: 5px 11px;
    border-radius: 20px;
    font-size: 10px;
    font-weight: 700;
}

.available {
    color: #16815e;
    background: #e4f5ed;
}

.occupied {
    color: #bc4b59;
    background: #fce9eb;
}

.maintenance {
    color: #a4772c;
    background: #fff2dc;
}

.hero {
    background: linear-gradient(
        90deg,
        rgba(17,39,62,.95),
        rgba(17,39,62,.65)
    ),
    url("https://images.unsplash.com/photo-1566073771259-6a8506099945?w=1600");

    background-size: cover;
    background-position: center;
    padding: 40px;
    border-radius: 16px;
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    color: white !important;
}

.hero p {
    color: #e5e9ed;
}

div[data-testid="stForm"] {
    background: white;
    padding: 22px;
    border-radius: 13px;
    border: 1px solid #e6e9ed;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def money(value):
    return f"₹{int(value):,}"


def badge(status):
    css = {
        "Available": "available",
        "Occupied": "occupied",
        "Maintenance": "maintenance"
    }.get(status, "available")

    return f'<span class="status {css}">{status.upper()}</span>'


# ==========================================
# PREMIUM HOTEL WEBSITE NAVIGATION
# ==========================================

PAGES = [
    ("Dashboard", "Overview"),
    ("Room Management", "Rooms"),
    ("New Reservation", "Bookings"),
    ("Reservations", "Reservations"),
    ("Housekeeping", "Housekeeping"),
    ("Analytics", "Analytics"),
]

if "active_page" not in st.session_state:
    st.session_state.active_page = "Dashboard"

# Brand and manager identity row
brand_col, profile_col = st.columns([4, 1], vertical_alignment="center")
with brand_col:
    st.markdown("""
    <div class="top-brand">Velora Stay</div>
    <div class="brand-sub">LUXURY HOSPITALITY MANAGEMENT</div>
    """, unsafe_allow_html=True)
with profile_col:
    st.markdown("""
    <div style="display:flex;justify-content:flex-end;align-items:center;gap:10px;">
        <div style="text-align:right;color:#18334f;line-height:1.45">
            <b style="font-size:12px">HOTEL MANAGER</b><br>
            <span style="font-size:11px;color:#8994a1">Administrator · Rishikesh</span>
        </div>
        <div style="width:36px;height:36px;border-radius:50%;background:#edf1f5;
                    color:#18334f;display:flex;align-items:center;justify-content:center;
                    font-size:14px;font-weight:700;border:1px solid #e2e7ec;">HM</div>
    </div>
    """, unsafe_allow_html=True)

# One continuous, understated navigation bar
with st.container(key="hotel_navbar"):
    nav_cols = st.columns([1.0, 0.72, 1.0, 1.12, 0.72, 0.82], gap="small")
    for col, (page_name, label) in zip(nav_cols, PAGES):
        with col:
            if st.button(
                label,
                key=f"nav_{page_name}",
                type="primary" if st.session_state.active_page == page_name else "secondary",
                use_container_width=True,
            ):
                st.session_state.active_page = page_name
                st.rerun()

page = st.session_state.active_page

left, right = st.columns([3, 1])
with left:
    st.caption("LUXURY HOSPITALITY MANAGEMENT PLATFORM")
with right:
    st.markdown(
        f"<div style='text-align:right;color:#8994a1;font-size:12px'>"
        f"{date.today().strftime('%d %B %Y')}</div>",
        unsafe_allow_html=True
    )


# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    st.markdown("""
    <div class="hero">
        <p style="letter-spacing:3px;font-size:11px">
            WELCOME TO AURELIA
        </p>
        <h1>Hotel Overview</h1>
        <p>
            Manage your hotel operations, rooms and guest experience
            from one elegant workspace.
        </p>
    </div>
    """, unsafe_allow_html=True)

    rooms = st.session_state.rooms

    total = len(rooms)
    available = sum(r["status"] == "Available" for r in rooms)
    occupied = sum(r["status"] == "Occupied" for r in rooms)
    maintenance = sum(r["status"] == "Maintenance" for r in rooms)

    occupancy = round((occupied / total) * 100) if total else 0

    a, b, c, d = st.columns(4)

    a.metric("Total Rooms", total)
    b.metric("Available Rooms", available)
    c.metric("Occupied Rooms", occupied)
    d.metric("Occupancy Rate", f"{occupancy}%")

    st.write("")
    st.subheader("Featured Rooms")

    cols = st.columns(3)

    for i, room in enumerate(rooms[:3]):

        with cols[i]:

            st.image(room["image"], use_container_width=True)

            st.markdown(f"**{room['name']}**")

            st.markdown(
                badge(room["status"]),
                unsafe_allow_html=True
            )

            st.caption(
                f"Room {room['number']} · {room['capacity']} Guests"
            )

            st.markdown(
                f"**{money(room['price'])}** / night"
            )

    st.divider()

    st.subheader("Hotel Operations")

    x, y = st.columns(2)

    with x:
        st.markdown("**Room Availability**")

        st.bar_chart(pd.DataFrame({
            "Rooms": [available, occupied, maintenance]
        }, index=["Available", "Occupied", "Maintenance"]))

    with y:
        st.markdown("**Quick Actions**")

        st.info("Create reservations and manage your hotel inventory.")

        if st.button("Create New Reservation", type="primary"):
            st.session_state.active_page = "New Reservation"
            st.rerun()


# ==========================================
# ROOM MANAGEMENT
# ==========================================

elif page == "Room Management":

    st.title("Room Management")

    st.caption("Manage room categories, pricing and availability.")

    rooms = st.session_state.rooms

    x, y = st.columns([2, 1])

    with x:
        search = st.text_input(
            "Search room",
            placeholder="Search room number or category..."
        )

    with y:
        status_filter = st.selectbox(
            "Room Status",
            ["All", "Available", "Occupied", "Maintenance"]
        )

    filtered = [
        r for r in rooms
        if (
            search.lower() in r["name"].lower()
            or search.lower() in r["number"].lower()
        )
        and (
            status_filter == "All"
            or r["status"] == status_filter
        )
    ]

    cols = st.columns(3, gap="large")

    for i, room in enumerate(filtered):
        with cols[i % 3]:
            # Render the room photo with Streamlit instead of embedding an
            # <img> tag in text. This avoids HTML being displayed literally.
            st.image(room["image"], use_container_width=True)

            st.markdown(
                f"""
                <div class="room-card">
                    <div class="room-content">
                        <div class="room-title">{room['name']}</div>
                        <p class="room-info">
                            Room {room['number']} &nbsp;·&nbsp; {room['capacity']} Guests
                        </p>
                        {badge(room['status'])}
                        <p class="room-info" style="margin-top:12px">
                            {room['amenities']}
                        </p>
                        <div class="room-price">
                            {money(room['price'])}
                            <span style="font-size:11px;font-weight:400">/ night</span>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if room["status"] == "Available":
                if st.button(
                    "Book This Room",
                    key=f"book_{room['id']}",
                    type="primary",
                    use_container_width=True,
                ):
                    st.session_state.selected_room = room
                    st.session_state.active_page = "New Reservation"
                    st.rerun()

            with st.expander("Manage Room"):
                new_status = st.selectbox(
                    "Update Status",
                    ["Available", "Occupied", "Maintenance"],
                    index=["Available", "Occupied", "Maintenance"].index(room["status"]),
                    key=f"status_{room['id']}",
                )
                if st.button("Save Changes", key=f"save_{room['id']}"):
                    for stored in st.session_state.rooms:
                        if stored["number"] == room["number"]:
                            stored["status"] = new_status
                    st.success("Room status updated.")
                    st.rerun()

    st.divider()

    with st.expander("＋ Add New Room"):

        with st.form("add_room"):

            a, b, c = st.columns(3)

            number = a.text_input("Room Number")
            name = b.text_input("Room Category")
            price = c.number_input(
                "Price per Night",
                min_value=500,
                value=4500
            )

            capacity = a.number_input(
                "Guest Capacity",
                min_value=1,
                value=2
            )

            amenities = b.text_input("Amenities")

            submit = st.form_submit_button("Add Room")

            if submit:

                if not number.strip() or not name.strip():
                    st.error("Enter room number and category.")

                elif any(str(r["number"]) == number.strip() for r in st.session_state.rooms):
                    st.error("Room number already exists.")

                else:
                    new_room = {
                        "id": len(st.session_state.rooms) + 1,
                        "number": number.strip(),
                        "name": name.strip(),
                        "price": int(price),
                        "capacity": int(capacity),
                        "status": "Available",
                        "image": ROOMS[0]["image"],
                        "amenities": amenities
                    }

                    st.session_state.rooms.append(new_room)

                    st.success("Room added successfully!")
                    st.rerun()


# ==========================================
# NEW RESERVATION
# ==========================================

elif page == "New Reservation":

    st.title("New Reservation")

    st.caption("Create a guest reservation.")

    available_rooms = [
        r for r in st.session_state.rooms
        if r["status"] == "Available"
    ]

    if not available_rooms:

        st.warning("No available rooms currently.")

    else:

        with st.form("reservation_form"):

            st.subheader("Guest Information")

            a, b = st.columns(2)

            guest = a.text_input("Guest Full Name")
            email = b.text_input("Email Address")
            phone = a.text_input("Phone Number")

            guests = b.number_input(
                "Number of Guests",
                min_value=1,
                value=2
            )

            st.divider()

            st.subheader("Stay Details")

            a, b = st.columns(2)

            room_labels = [
                f"{r['number']} - {r['name']} ({money(r['price'])})"
                for r in available_rooms
            ]

            selected = st.session_state.get("selected_room")

            default_index = next(
                (
                    i for i, r in enumerate(available_rooms)
                    if selected and r["number"] == selected["number"]
                ),
                0
            )

            selected_label = a.selectbox(
                "Select Room",
                room_labels,
                index=default_index
            )

            room = available_rooms[room_labels.index(selected_label)]

            checkin = b.date_input(
                "Check-in Date",
                value=date.today() + timedelta(days=1),
                min_value=date.today()
            )

            checkout = a.date_input(
                "Check-out Date",
                value=date.today() + timedelta(days=2),
                min_value=date.today() + timedelta(days=1)
            )

            special = b.text_input("Special Requests")

            nights = max((checkout - checkin).days, 0)

            total_price = nights * room["price"]

            st.info(
                f"Estimated Booking Amount: **{money(total_price)}**"
            )

            submit = st.form_submit_button(
                "Confirm Reservation",
                type="primary",
                use_container_width=True
            )

           
submit = st.button("Confirm Booking")

if submit:

    if not guest.strip() or not phone.strip() or not email.strip():
        st.error("Please enter guest name, email and phone number.")

    elif checkout <= checkin:
        st.error("Check-out must be after check-in.")

    elif guests > room["capacity"]:
        st.error(f"This room allows only {room['capacity']} guests.")

    else:

        booking_data = {
            "guest_name": guest.strip(),
            "email": email.strip(),
            "phone": phone.strip(),
            "guests": int(guests),
            "room_id": int(room["id"]),
            "check_in": str(checkin),
            "check_out": str(checkout),
            "special_requests": special.strip()
        }

        try:
            with st.spinner("Processing your reservation..."):

                response = requests.post(
                    API + "/bookings",
                    json=booking_data,
                    timeout=30
                )

            if response.status_code == 200:

                result = response.json()

                st.success("Reservation created successfully!")

                st.subheader("Booking Confirmation")

                st.write("Booking ID:", result["booking_id"])
                st.write("Guest:", result["guest_name"])
                st.write("Room:", result["room"])
                st.write("Total Amount:", money(result["total_amount"]))
                st.write("Booking Status:", result["status"])

                if result["email_sent"]:
                    st.success("Confirmation email sent successfully!")
                else:
                    st.warning(result["email_message"])

                st.json(result)

            else:
                try:
                    error_data = response.json()
                    st.error(error_data.get("detail", "Booking failed."))
                except ValueError:
                    st.error("Booking failed. Please try again.")

        except requests.exceptions.ConnectionError:
            st.error("Cannot connect to hotel backend. Please start FastAPI.")

        except requests.exceptions.Timeout:
            st.error("Request timed out. Please check your backend.")

        except Exception as e:
            st.error(f"Unexpected error: {e}")



# ==========================================
# RESERVATIONS
# ==========================================

elif page == "Reservations":

    st.title("Reservations")

    st.caption("Manage all hotel bookings.")

    try:
        response = requests.get(
            API + "/bookings",
            timeout=3
        )

        if response.ok and response.json():

            st.dataframe(
                pd.DataFrame(response.json()),
                use_container_width=True,
                hide_index=True
            )

        elif st.session_state.reservations:

            st.dataframe(
                pd.DataFrame(st.session_state.reservations),
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No reservations available.")

    except requests.RequestException:

        if st.session_state.reservations:

            st.dataframe(
                pd.DataFrame(st.session_state.reservations),
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("Create your first reservation to see it here.")


# ==========================================
# HOUSEKEEPING OPERATIONS
# ==========================================

elif page == "Housekeeping":

    st.title("Housekeeping Operations")
    st.caption("Coordinate room cleaning, staff assignments and room readiness.")

    rooms = st.session_state.rooms
    tasks = st.session_state.housekeeping

    # Ensure newly added rooms also receive a housekeeping record.
    for room in rooms:
        room_no = str(room["number"])
        if room_no not in tasks:
            tasks[room_no] = {
                "status": "Ready" if room["status"] == "Available" else "Cleaning Required",
                "assigned_to": "Unassigned",
                "last_updated": str(date.today()),
                "notes": ""
            }

    ready_count = sum(t["status"] == "Ready" for t in tasks.values())
    cleaning_count = sum(t["status"] == "Cleaning Required" for t in tasks.values())
    progress_count = sum(t["status"] == "In Progress" for t in tasks.values())
    inspection_count = sum(t["status"] == "Inspection" for t in tasks.values())

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Ready Rooms", ready_count)
    m2.metric("Cleaning Required", cleaning_count)
    m3.metric("In Progress", progress_count)
    m4.metric("Awaiting Inspection", inspection_count)

    st.divider()
    st.subheader("Room Cleaning Schedule")

    f1, f2 = st.columns([2, 1])
    with f1:
        room_search = st.text_input(
            "Find a room",
            placeholder="Search by room number or room category...",
            key="housekeeping_search"
        ).strip().lower()
    with f2:
        task_filter = st.selectbox(
            "Filter by task status",
            ["All", "Ready", "Cleaning Required", "In Progress", "Inspection", "Maintenance Hold"],
            key="housekeeping_filter"
        )

    staff_options = ["Unassigned", "Priya Sharma", "Aman Verma", "Neha Singh", "Rahul Kumar"]
    visible_rooms = [
        room for room in rooms
        if (room_search in str(room["number"]).lower() or room_search in room["name"].lower())
        and (task_filter == "All" or tasks[str(room["number"])]["status"] == task_filter)
    ]

    if not visible_rooms:
        st.info("No rooms match the selected filters.")

    for room in visible_rooms:
        room_no = str(room["number"])
        task = tasks[room_no]
        with st.container(border=True):
            image_col, info_col, status_col, action_col = st.columns(
                [1.25, 1.65, 1.0, 2.0],
                vertical_alignment="center"
            )

            with image_col:
                # Display the same room photograph used in Room Management.
                # A visible fallback is shown if the remote image cannot load.
                try:
                    st.image(room.get("image", ""), use_container_width=True)
                except Exception:
                    st.markdown(
                        "<div style='height:135px;display:flex;align-items:center;"
                        "justify-content:center;background:#eef1f4;border-radius:10px;"
                        "color:#64748b;font-size:13px'>Room photo unavailable</div>",
                        unsafe_allow_html=True
                    )

            with info_col:
                st.markdown(f"**Room {room_no} · {room['name']}**")
                st.caption(f"Room occupancy: {room['status']} · Capacity: {room['capacity']} guests")
                st.caption(room.get("amenities", "Comfortable guest accommodation"))

            with status_col:
                st.markdown("**Housekeeping status**")
                st.write(task["status"])

            with action_col:
                with st.form(f"housekeeping_{room_no}"):
                    new_task_status = st.selectbox(
                        "Update cleaning status",
                        ["Ready", "Cleaning Required", "In Progress", "Inspection", "Maintenance Hold"],
                        index=["Ready", "Cleaning Required", "In Progress", "Inspection", "Maintenance Hold"].index(task["status"]),
                        key=f"hk_status_{room_no}"
                    )
                    assigned_to = st.selectbox(
                        "Assign housekeeping staff",
                        staff_options,
                        index=staff_options.index(task["assigned_to"]) if task["assigned_to"] in staff_options else 0,
                        key=f"hk_staff_{room_no}"
                    )
                    notes = st.text_input(
                        "Cleaning notes",
                        value=task["notes"],
                        placeholder="e.g. Replace towels, refill toiletries...",
                        key=f"hk_notes_{room_no}"
                    )
                    save_task = st.form_submit_button("Save Room Task", use_container_width=True)

                    if save_task:
                        tasks[room_no] = {
                            "status": new_task_status,
                            "assigned_to": assigned_to,
                            "last_updated": str(date.today()),
                            "notes": notes
                        }
                        st.success(f"Housekeeping task saved for Room {room_no}.")
                        st.rerun()

            if task["assigned_to"] != "Unassigned" or task["notes"]:
                detail_parts = []
                if task["assigned_to"] != "Unassigned":
                    detail_parts.append(f"Assigned to: {task['assigned_to']}")
                if task["notes"]:
                    detail_parts.append(f"Notes: {task['notes']}")
                st.caption(" · ".join(detail_parts) + f" · Updated {task['last_updated']}")

    st.caption("Housekeeping task updates are stored in this Streamlit session. Connect a database to retain them permanently.")


# ==========================================
# ANALYTICS
# ==========================================

elif page == "Analytics":

    st.title("Hotel Analytics")

    st.caption("Hotel inventory and room pricing overview.")

    df = pd.DataFrame(st.session_state.rooms)

    a, b = st.columns(2)

    with a:

        st.subheader("Rooms by Status")

        st.bar_chart(
            df.groupby("status").size()
        )

    with b:

        st.subheader("Room Pricing")

        st.bar_chart(
            df.groupby("name")["price"].mean()
        )

    st.divider()

    st.subheader("Inventory Details")

    st.dataframe(
        df[["number", "name", "price", "capacity", "status"]],
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown("""
<div style="
    text-align:center;
    color:#8994a1;
    font-size:11px;
    letter-spacing:1px;
    padding:15px;
">
    © 2026 AURELIA GRAND HOTEL
    · SMART HOTEL MANAGEMENT SYSTEM
</div>
""", unsafe_allow_html=True)
