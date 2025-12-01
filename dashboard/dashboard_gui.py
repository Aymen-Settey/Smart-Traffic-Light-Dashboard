import socket
import sys
import time
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Optional, Tuple

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from common.utils import deserialize
from dashboard.config import SERVER_IP, TCP_PORT

REFRESH_INTERVAL_SECONDS = 5
INTERSECTION_LABELS = {
    "A1": "Downtown – 1st & Main",
    "B2": "Harbor – 7th & Pine",
    "C3": "Uptown – 12th & Cedar",
    "D4": "Market District – 4th & Pine",
    "E5": "Riverside – Elm & 3rd",
}

LOCATION_POOL = [
    "Lakeside – Aurora & 9th",
    "City Center – 2nd & Monroe",
    "Financial Hub – 45th & West",
    "Harbor Front – Pier 2",
    "Tech Park – Innovation Blvd",
    "Midtown – 7th & Maple",
    "Old Town – King & 11th",
    "Arts District – Gallery & 3rd",
    "Greenbelt – Oak & 5th",
    "South Gate – Valley & 2nd",
]


def fetch_data_from_server() -> Tuple[Optional[Dict], Optional[str]]:
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((SERVER_IP, TCP_PORT))
        
        # Read 4-byte length header
        raw_len = sock.recv(4)
        if not raw_len:
            return None, "Server closed connection"
        msg_len = int.from_bytes(raw_len, 'big')
        
        # Read the rest of the data
        data = b""
        while len(data) < msg_len:
            packet = sock.recv(msg_len - len(data))
            if not packet:
                return None, "Incomplete data received"
            data += packet
            
        sock.close()
        return deserialize(data), None
    except OSError as exc:
        return None, f"Network error: {exc}"
    except Exception as exc:  # noqa: BLE001
        return None, f"Unexpected error: {exc}"


def resolve_location(inter_id: str) -> str:
    if "label_assignments" not in st.session_state:
        st.session_state["label_assignments"] = {}

    assignments = st.session_state["label_assignments"]

    if inter_id in assignments:
        return assignments[inter_id]

    if inter_id in INTERSECTION_LABELS:
        label = INTERSECTION_LABELS[inter_id]
        assignments[inter_id] = label
        return label

    used_labels = set(assignments.values())
    available_labels = [label for label in LOCATION_POOL if label not in used_labels]

    if available_labels:
        rng = random.Random(inter_id)
        rng.shuffle(available_labels)
        label = available_labels[0]
    else:
        label = f"Intersection {inter_id}"

    assignments[inter_id] = label
    return label


def format_rows(timings: Dict) -> Dict:
    rows = {}
    for inter_id, timing in sorted(timings.items()):
        display_name = resolve_location(inter_id)
        cycle = timing.green_duration + timing.red_duration
        rows[inter_id] = {
            "Intersection": inter_id,
            "Name / Location": display_name,
            "Green (s) 🟢": round(timing.green_duration, 1),
            "Red (s) 🔴": round(timing.red_duration, 1),
            "Cycle (s)": round(cycle, 1),
            "Last Update": datetime.fromtimestamp(timing.timestamp).strftime('%H:%M:%S'),
        }
    return rows


def trigger_rerun():
    if hasattr(st, "rerun"):
        st.rerun()
        return
    if hasattr(st, "experimental_rerun"):
        st.experimental_rerun()  # type: ignore[attr-defined]
        return
    try:
        from streamlit.runtime.scriptrunner import RerunException, RerunData  # type: ignore # pragma: no cover

        raise RerunException(RerunData(widget_states=None))
    except Exception:
        st.warning("Please reload the page to continue updates.")


def main():
    st.set_page_config(
        page_title="Smart Traffic Light Dashboard",
        page_icon="🚦",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    st.title("Smart Traffic Light Dashboard")
    st.caption("Live view of computed timings for every connected intersection.")

    st.sidebar.header("Controls")
    st.sidebar.write(f"Server: `{SERVER_IP}:{TCP_PORT}`")

    if "refresh_cooldown_until" not in st.session_state:
        st.session_state["refresh_cooldown_until"] = datetime.min

    now = datetime.now()
    cooldown_remaining = max(
        0, int((st.session_state["refresh_cooldown_until"] - now).total_seconds())
    )
    cooldown_over = cooldown_remaining == 0

    button_label = (
        "Refresh now" if cooldown_over else f"Refresh available in {cooldown_remaining}s"
    )
    refresh_pressed = st.sidebar.button(button_label, disabled=not cooldown_over)

    refresh_requested = False
    if refresh_pressed and cooldown_over:
        st.session_state["refresh_cooldown_until"] = now + timedelta(
            seconds=REFRESH_INTERVAL_SECONDS
        )
        refresh_requested = True

    if not cooldown_over:
        time.sleep(0.5)
        trigger_rerun()

    if "timings" not in st.session_state or refresh_requested:
        data, error = fetch_data_from_server()
        st.session_state["timings"] = data
        st.session_state["error"] = error
        st.session_state["last_update"] = datetime.now()

    timings = st.session_state.get("timings")
    error = st.session_state.get("error")
    last_update = st.session_state.get("last_update")

    if error:
        st.error(error)
        st.info(
            "Ensure the server is running and reachable, then use the refresh button."
        )
        return

    if not timings:
        st.warning("No intersections have reported data yet.")
        return

    rows = format_rows(timings)
    intersection_count = len(rows)

    col1, col2, col3 = st.columns(3)
    col1.metric("Active intersections", intersection_count)

    avg_green = sum(row["Green (s) 🟢"] for row in rows.values()) / intersection_count
    avg_red = sum(row["Red (s) 🔴"] for row in rows.values()) / intersection_count
    col2.metric("Avg green phase", f"{avg_green:.1f} s")
    col3.metric("Avg red phase", f"{avg_red:.1f} s")

    if last_update:
        st.caption(f"Last update: {last_update.strftime('%Y-%m-%d %H:%M:%S')}")

    df = pd.DataFrame(list(rows.values()))
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "Tip: use the refresh button every "
        f"{REFRESH_INTERVAL_SECONDS} seconds to get new data."
    )


if __name__ == "__main__":
    main()
