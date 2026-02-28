import streamlit as st
import pandas as pd
import pydeck as pdk

st.title("Run Through Time")

# -----------------------------
# Run route (major points)
# -----------------------------
RUN_ROUTE = [
    (37.780669296326344, -122.51176805181827),  # start before Sutro Baths
    (37.7804, -122.5136),                        # Sutro Baths
    (37.7970, -122.4500),
    (37.8020, -122.4490),                        # Palace of Fine Arts
    (37.80428878415163, -122.44842064651365),   # past Palace of Fine Arts
]

# PyDeck PathLayer expects coordinates in [lon, lat] order
path_coordinates = [[lon, lat] for lat, lon in RUN_ROUTE]

# DataFrame for the route
route_df = pd.DataFrame({
    "path": [path_coordinates]
})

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
# Landmarks with URL triggers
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

# Prepare DataFrame for landmarks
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
# Session state for runner
# -----------------------------
if "step" not in st.session_state:
    st.session_state.step = 0

# Button to advance runner along the route
if st.button("Advance Runner"):
    if st.session_state.step < len(RUN_ROUTE) - 1:
        st.session_state.step += 1

# Current runner location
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
# Render the map
# -----------------------------
view_state = pdk.ViewState(latitude=lat, longitude=lon, zoom=15, pitch=0)

r = pdk.Deck(
    layers=[route_layer, world_layer, runner_layer],
    initial_view_state=view_state,
    tooltip={"text": "{name}"},
)

st.pydeck_chart(r)

# -----------------------------
# Trigger landmark messages
# -----------------------------
triggered = [
    data for (w_lat, w_lon), data in WORLD_MODELS.items()
    if abs(lat - w_lat) < 0.0005 and abs(lon - w_lon) < 0.0005
]

if triggered:
    for landmark in triggered:
        st.success(f"Arrived at {landmark['name']}")
        st.markdown(f"[Travel back in time]({landmark['url']})")