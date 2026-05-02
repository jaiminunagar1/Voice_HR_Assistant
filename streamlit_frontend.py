import streamlit as st
import datetime as dt
import requests
from enum import Enum

st.set_page_config(page_title="HR Interview Dashboard", layout="centered")
st.title("🧑‍💼 HR Interview Assistant Dashboard")

base_url = st.text_input("Backend URL", "http://localhost:8000").rstrip("/")

ROLES = ["Data Engineer", "Data Analyst", "AI Engineer"]

# ─────────────────────────────────────────────
# Schedule Interview
# ─────────────────────────────────────────────
st.header("📅 Schedule Interview")

name          = st.text_input("Candidate Name", key="schedule_name")
role          = st.selectbox("Role", ROLES, key="schedule_role")
experience    = st.number_input("Years of Experience", min_value=0, max_value=50, step=1, key="schedule_exp")
schedule_date = st.date_input("Preferred Date", value=dt.date.today() + dt.timedelta(days=1), key="schedule_date")
schedule_time = st.time_input("Preferred Time", value=dt.time(10, 0), key="schedule_time")

if st.button("Schedule Interview"):
    if not name.strip():
        st.warning("Please enter a candidate name.")
    else:
        preferred_dt = dt.datetime.combine(schedule_date, schedule_time)
        payload = {
            "name":             name.strip(),
            "role":             role,
            "experience_years": int(experience),
            "preferred_time":   preferred_dt.isoformat(),
            "source":           "streamlit_dashboard",
        }
        try:
            resp = requests.post(f"{base_url}/api/v1/schedule-interview", json=payload, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            st.success(f"✅ {data.get('message', 'Interview scheduled!')}")
            if data.get("scheduled_time"):
                st.info(f"🕐 Scheduled at: {data['scheduled_time']}  |  👤 Interviewer: {data.get('interviewer', 'N/A')}")
        except requests.HTTPError:
            st.error(f"Error: {resp.json().get('detail', resp.text)}")
        except requests.RequestException as exc:
            st.error(f"Request failed: {exc}")

st.divider()

# ─────────────────────────────────────────────
# Cancel / Update Interview
# ─────────────────────────────────────────────
st.header("✏️ Cancel / Update Interview")

cu_name   = st.text_input("Candidate Name", key="cu_name")
cu_action = st.radio("Action", ["cancel", "update"], horizontal=True, key="cu_action")

cu_new_date = None
cu_new_time = None
if cu_action == "update":
    cu_new_date = st.date_input("New Date", value=dt.date.today() + dt.timedelta(days=1), key="cu_date")
    cu_new_time = st.time_input("New Time", value=dt.time(10, 0), key="cu_time")

if st.button("Submit"):
    if not cu_name.strip():
        st.warning("Please enter a candidate name.")
    else:
        new_time = None
        if cu_action == "update":
            if cu_new_date is None or cu_new_time is None:
                st.warning("Please provide a new date and time for rescheduling.")
                st.stop()
            new_time = dt.datetime.combine(cu_new_date, cu_new_time).isoformat()

        payload = {
            "name":     cu_name.strip(),
            "action":   cu_action,
            "new_time": new_time,
        }
        try:
            resp = requests.post(f"{base_url}/api/v1/cancel-update-interview", json=payload, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            st.success(f"✅ {data.get('message', 'Operation successful!')}")
        except requests.HTTPError:
            st.error(f"Error: {resp.json().get('detail', resp.text)}")
        except requests.RequestException as exc:
            st.error(f"Request failed: {exc}")

st.divider()

# ─────────────────────────────────────────────
# Check Availability
# ─────────────────────────────────────────────
st.header("🔍 Check Availability")

avail_role = st.selectbox("Role", ROLES, key="avail_role")

if st.button("Check Availability"):
    payload = {"role": avail_role}
    try:
        resp = requests.post(f"{base_url}/api/v1/check-availability", json=payload, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        slots = data.get("slots", [])
        if not slots:
            st.warning("No available slots found for this role.")
        else:
            st.success(f"✅ Found {len(slots)} available slot(s)")
            # Flatten for dataframe display
            display = [
                {
                    "Interviewer":        s.get("interviewer"),
                    "Available Slot":     s.get("available_slot"),
                    "Role":               s.get("role"),
                    "Duration (minutes)": s.get("duration_minutes"),
                }
                for s in slots
            ]
            st.dataframe(display, use_container_width=True, hide_index=True)

    except requests.HTTPError:
        st.error(f"Error: {resp.json().get('detail', resp.text)}")
    except requests.RequestException as exc:
        st.error(f"Request failed: {exc}")