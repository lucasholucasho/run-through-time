import streamlit as st
import pandas as pd
import pydeck as pdk
import time

st.title("Run Through Time")

# -----------------------------
# Session state
# -----------------------------
if "step" not in st.session_state:
    st.session_state.step = 0
if "destination" not in st.session_state:
    st.session_state.destination = ""
if "activity" not in st.session_state:
    st.session_state.activity = ""
if "submitted" not in st.session_state:
    st.session_state.submitted = False

# -----------------------------
# Step 1: Input form
# -----------------------------
if not st.session_state.submitted:
    st.write("### Where are you finishing?")
    with st.form("destination_form"):
        destination_input = st.text_input("End at:")
        activity_input = st.radio(
            "Select your activity:",
            ["Run", "Walk", "Hike", "Bike", "Swim"]
        )
        target_miles_input = st.number_input(
           "How many miles do you want to go?", min_value=0.1, step=0.1
        )
        submitted = st.form_submit_button("Submit")
        if submitted:
            if destination_input.strip() == "":
                st.warning("Please enter a destination before submitting.")
            else:
                st.session_state.destination = destination_input
                st.session_state.activity = activity_input
                st.session_state.target_miles = target_miles_input
                st.session_state.submitted = True

# -----------------------------
# Step 2: Map & demo
# -----------------------------
if st.session_state.submitted:
    st.write(f"Generating **{st.session_state.target_miles}-mile** route for **{st.session_state.activity}** to **{st.session_state.destination}**")

    # -----------------------------
    # Pre-defined route (demo)
    # -----------------------------
    RUN_ROUTE = [
        (37.780669296326344, -122.51176805181827),  # start before Sutro Baths
        (37.7804, -122.5136),                        # Sutro Baths
        (37.7970, -122.4500),
        (37.8020, -122.4490)                        # Palace of Fine Arts
    ]
    path_coordinates = [[lon, lat] for lat, lon in RUN_ROUTE]
    route_df = pd.DataFrame({"path": [path_coordinates]})

    route_layer = pdk.Layer(
        "PathLayer",
        data=route_df,
        get_path="path",
        get_width=2,
        width_scale=1,
        width_min_pixels=1,
        get_color=[0, 0, 255],
        pickable=False,
    )

    # -----------------------------
    # Landmarks
    # -----------------------------
    WORLD_MODELS = {
        (37.7804, -122.5136): {
            "name": "Sutro Baths",
            "url": "https://marble.worldlabs.ai/world/2704656d-5c7e-4c5c-960f-9cc349f4e300?mode=view"
        },
        (37.8020, -122.4490): {
            "name": "Palace of Fine Arts",
            "url": "https://marble.worldlabs.ai/world/9b85ea86-2cd8-4da6-b687-794d8be0c385?mode=view"
        },
    }

    world_df = pd.DataFrame(
        [(lat, lon, data["name"]) for (lat, lon), data in WORLD_MODELS.items()],
        columns=["lat", "lon", "name"]
    )

    world_layer = pdk.Layer(
        "ScatterplotLayer",
        data=world_df,
        get_position="[lon, lat]",
        get_color=[0, 255, 0],
        get_radius=6,
        pickable=True,
    )

    # -----------------------------
    # Runner
    # -----------------------------
    if st.button("Advance"):
        if st.session_state.step < len(RUN_ROUTE) - 1:
            st.session_state.step += 1

    lat, lon = RUN_ROUTE[st.session_state.step]
    runner_df = pd.DataFrame([[lat, lon]], columns=["lat", "lon"])

    runner_layer = pdk.Layer(
        "ScatterplotLayer",
        data=runner_df,
        get_position="[lon, lat]",
        get_color=[255, 0, 0],
        get_radius=8,
    )

    # -----------------------------
    # Map + spinner
    # -----------------------------
    with st.spinner(f"Generating route for {st.session_state.activity} to {st.session_state.destination} …"):
        time.sleep(1)  # simulate loading
        view_state = pdk.ViewState(latitude=lat, longitude=lon, zoom=15, pitch=0)
        r = pdk.Deck(
            layers=[route_layer, world_layer, runner_layer],
            initial_view_state=view_state,
            tooltip={"text": "{name}"},
        )
        st.pydeck_chart(r)

    # -----------------------------
    # Landmarks trigger
    # -----------------------------
    triggered = [
        data for (w_lat, w_lon), data in WORLD_MODELS.items()
        if abs(lat - w_lat) < 0.0005 and abs(lon - w_lon) < 0.0005
    ]

    if triggered:
        for landmark in triggered:
            st.success(f"Arrived at landmark: {landmark['name']}")
            st.markdown(f"[Step into history!]({landmark['url']})")