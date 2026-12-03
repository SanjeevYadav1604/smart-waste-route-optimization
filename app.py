import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium

from src.data import generate_bins
from src.optimizer import optimize_route, route_distance_km

st.set_page_config(page_title="Smart Waste Route Optimizer", page_icon="♻️", layout="wide")

st.title("♻️ Smart Waste Collection Route Optimization")
st.caption("Vehicle-routing heuristics with simulated fill-level sensing")

with st.sidebar:
    st.header("Simulation settings")
    number_of_bins = st.slider("Number of smart bins", 8, 40, 18)
    fill_threshold = st.slider("Collection threshold (%)", 30, 95, 70, 5)
    vehicle_capacity = st.slider("Vehicle capacity (bins)", 3, 20, 10)
    random_seed = st.number_input("Simulation seed", min_value=1, max_value=9999, value=42)

bins = generate_bins(number_of_bins, int(random_seed))
bins["needs_collection"] = bins["fill_level"] >= fill_threshold
urgent = bins[bins["needs_collection"]].copy()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total bins", len(bins))
col2.metric("Bins needing collection", len(urgent))
col3.metric("Average fill level", f"{bins['fill_level'].mean():.1f}%")
col4.metric("Collection threshold", f"{fill_threshold}%")

st.subheader("Smart-bin sensor readings")
st.dataframe(
    bins[["bin_id", "fill_level", "latitude", "longitude", "needs_collection"]]
    .rename(columns={"bin_id": "Bin ID", "fill_level": "Fill level (%)",
                     "latitude": "Latitude", "longitude": "Longitude",
                     "needs_collection": "Needs collection"}),
    use_container_width=True,
    hide_index=True
)

# Use a fixed simulated depot near the centre of the generated area.
depot = (30.3250, 78.0410)

st.subheader("Collection route")
if urgent.empty:
    st.info("No bins meet the current collection threshold. Lower the threshold to generate a route.")
    route_bins = urgent
else:
    route_bins = urgent.sort_values("fill_level", ascending=False).copy()

if not route_bins.empty:
    route_records = route_bins.to_dict("records")
    route = optimize_route(depot, route_records)
    # Limit one vehicle's stops to its capacity; additional bins are shown as pending.
    active_route = route[:int(vehicle_capacity)]
    pending_ids = {item["bin_id"] for item in route[int(vehicle_capacity):]}
    active_distance = route_distance_km(depot, active_route)

    left, right = st.columns([1.3, 1])
    with left:
        st.markdown(f"**Recommended stops for this vehicle:** {len(active_route)}")
        st.markdown(f"**Estimated route distance:** {active_distance:.2f} km")
        if pending_ids:
            st.warning(f"{len(pending_ids)} bins remain for another trip because of the vehicle capacity limit.")
        route_table = pd.DataFrame([
            {"Stop": i + 1, "Bin ID": b["bin_id"], "Fill level (%)": b["fill_level"],
             "Latitude": b["latitude"], "Longitude": b["longitude"]}
            for i, b in enumerate(active_route)
        ])
        st.dataframe(route_table, use_container_width=True, hide_index=True)

    with right:
        st.markdown("**Route map**")
        map_view = folium.Map(location=depot, zoom_start=13, control_scale=True)
        folium.Marker(depot, tooltip="Collection depot",
                      icon=folium.Icon(color="blue", icon="home")).add_to(map_view)
        for b in bins.to_dict("records"):
            color = "red" if b["needs_collection"] else "green"
            folium.CircleMarker(
                location=(b["latitude"], b["longitude"]),
                radius=7,
                color=color,
                fill=True,
                fill_opacity=0.85,
                tooltip=f"{b['bin_id']} — {b['fill_level']}%"
            ).add_to(map_view)
        route_points = [depot] + [(b["latitude"], b["longitude"]) for b in active_route] + ([depot] if active_route else [])
        if len(route_points) > 1:
            folium.PolyLine(route_points, color="blue", weight=4, opacity=0.8,
                            tooltip="Suggested collection route").add_to(map_view)
        st_folium(map_view, use_container_width=True, height=480)

    st.caption("Green markers are below the collection threshold; red markers need collection. Blue line shows the selected vehicle route.")
else:
    st.info("Change the threshold or simulation seed to explore different collection scenarios.")

st.subheader("How the heuristic works")
st.markdown("""
1. **Fill-level sensing:** simulated sensors provide a percentage for each bin.
2. **Prioritization:** bins at or above the selected threshold are marked for collection.
3. **Route construction:** a nearest-neighbour heuristic chooses the next closest bin.
4. **Route improvement:** a 2-opt heuristic attempts to reduce unnecessary travel.
5. **Capacity constraint:** the first vehicle is assigned up to its selected stop capacity; remaining bins are flagged for another trip.

**Note:** This is a prototype using simulated coordinates and fill levels. For real deployment, replace the simulator with IoT sensor/API data and use road-network distances from a routing service.
""")
