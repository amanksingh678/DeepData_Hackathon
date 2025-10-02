import os
import io
import json
import time
import textwrap
from typing import List, Optional, Tuple

import pandas as pd
import numpy as np
import streamlit as st

# Optional plotting backends
try:
	from streamlit_vizzu import VizzuChart  # type: ignore
	VIZZU_AVAILABLE = True
except Exception:
	VIZZU_AVAILABLE = False

import plotly.express as px
import plotly.graph_objects as go
import pydeck as pdk
import requests

###############################################################################
# UI Styling Helpers
###############################################################################

def inject_css() -> None:
	st.markdown(
		"""
		<style>
			/* App background gradient */
			.stApp {
				background: radial-gradient(1200px circle at 10% 10%, #0b1220 0%, #0b1220 30%, #0f172a 60%, #0b1220 100%) !important;
			}
			/* Glass panels */
			.block-container {
				padding-top: 1.2rem;
			}
			div[data-testid="stMetric"] {
				background: rgba(17,24,39,0.55);
				border: 1px solid rgba(255,255,255,0.06);
				border-radius: 14px;
				padding: 16px;
				backdrop-filter: blur(8px);
			}
			/* Expander style */
			details {
				background: rgba(17,24,39,0.45);
				border-radius: 12px;
				border: 1px solid rgba(255,255,255,0.06);
			}
			/* Tabs style */
			[data-baseweb="tab-list"] {
				background: rgba(17,24,39,0.55);
				border-radius: 12px;
				padding: 6px;
				border: 1px solid rgba(255,255,255,0.06);
			}
			/* Headings */
			h1, h2, h3, h4 { letter-spacing: 0.2px; }
		</style>
		""",
		unsafe_allow_html=True,
	)

###############################################################################
# Configuration & Constants
###############################################################################
APP_TITLE = "Urban Pluvial Flood Risk – Interactive Dashboard"
CSV_PATH = os.path.join("env", "urban_pluvial_flood_risk_cleaned.csv")

CITY_COL = "city_name"
LAT_COL = "latitude"
LON_COL = "longitude"
ELEV_COL = "elevation_m"
RAIN_INT_COL = "historical_rainfall_intensity_mm_hr"
RETURN_PERIOD_COL = "return_period_years"
RISK_LABELS_COL = "risk_labels"
IS_MONITOR_COL = "is_monitor"

# Land use and soil columns are one-hot encoded; gather programmatically
LAND_USE_PREFIX = "land_use_"
SOIL_PREFIX = "soil_group_"
DRAIN_PREFIX = "storm_drain_type_"

###############################################################################
# Utilities
###############################################################################
@st.cache_data(show_spinner=True)
def load_data(csv_path: str) -> pd.DataFrame:
	if not os.path.exists(csv_path):
		st.error(f"CSV not found at {csv_path}")
		return pd.DataFrame()
	try:
		df = pd.read_csv(csv_path)
		return df
	except Exception as e:
		st.error(f"Failed to read data: {e}")
		return pd.DataFrame()


def get_one_hot_columns(df: pd.DataFrame, prefix: str) -> List[str]:
	return [c for c in df.columns if c.startswith(prefix)]


def extract_event_dates(df: pd.DataFrame) -> List[str]:
	# Parses tags like "event_2024-09-25" from risk_labels
	dates: List[str] = []
	if RISK_LABELS_COL not in df:
		return dates
	for labels in df[RISK_LABELS_COL].dropna().astype(str):
		for token in labels.split("|"):
			if token.startswith("event_"):
				dates.append(token.replace("event_", ""))
	return sorted(list({d for d in dates}))


###############################################################################
# Filtering sidebar
###############################################################################

def sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
	st.sidebar.header("Filters")

	cities = sorted(df[CITY_COL].dropna().unique().tolist()) if CITY_COL in df else []
	selected_cities = st.sidebar.multiselect("Cities", options=cities, default=cities[:5])

	land_use_cols = get_one_hot_columns(df, LAND_USE_PREFIX)
	soil_cols = get_one_hot_columns(df, SOIL_PREFIX)
	drain_cols = get_one_hot_columns(df, DRAIN_PREFIX)

	selected_land_uses = st.sidebar.multiselect("Land use", options=land_use_cols)
	selected_soils = st.sidebar.multiselect("Soil groups", options=soil_cols)
	selected_drains = st.sidebar.multiselect("Storm drain types", options=drain_cols)

	risk_tag_options = [
		"monitor",
		"low_lying",
		"ponding_hotspot",
		"extreme_rain_history",
		"sparse_drainage",
	]
	selected_risk_tags = st.sidebar.multiselect("Risk tags", options=risk_tag_options)

	# Rainfall intensity range
	if RAIN_INT_COL in df:
		min_rain, max_rain = float(df[RAIN_INT_COL].min()), float(df[RAIN_INT_COL].max())
		rain_range = st.sidebar.slider("Rainfall intensity (mm/hr)", min_rain, max_rain, (min_rain, max_rain))
	else:
		rain_range = None

	# Dynamic date extracted from labels
	event_dates = extract_event_dates(df)
	selected_event = st.sidebar.selectbox("Event date (from labels)", options=["All"] + event_dates, index=0)

	filtered = df.copy()
	if selected_cities:
		filtered = filtered[filtered[CITY_COL].isin(selected_cities)]

	for c in selected_land_uses:
		filtered = filtered[filtered[c] == True]
	for s in selected_soils:
		filtered = filtered[filtered[s] == True]
	for d in selected_drains:
		filtered = filtered[filtered[d] == True]

	if selected_risk_tags and RISK_LABELS_COL in filtered:
		mask = filtered[RISK_LABELS_COL].fillna("").astype(str).apply(
			lambda x: all(tag in x for tag in selected_risk_tags)
		)
		filtered = filtered[mask]

	if rain_range and RAIN_INT_COL in filtered:
		filtered = filtered[(filtered[RAIN_INT_COL] >= rain_range[0]) & (filtered[RAIN_INT_COL] <= rain_range[1])]

	if selected_event != "All" and RISK_LABELS_COL in filtered:
		filtered = filtered[filtered[RISK_LABELS_COL].fillna("").str.contains(f"event_{selected_event}")]

	st.sidebar.markdown("---")
	st.sidebar.caption("Use filters to refine the map and charts. Export tools below.")
	return filtered


###############################################################################
# Narrative / insights
###############################################################################

def render_narrative(df: pd.DataFrame) -> None:
	st.subheader("Guided Insights")
	if df.empty:
		st.info("No data after filters. Adjust filters to see insights.")
		return

	num_segments = len(df)
	cities = ", ".join(sorted(df[CITY_COL].unique().tolist())[:6]) if CITY_COL in df else ""
	avg_rain = df[RAIN_INT_COL].mean() if RAIN_INT_COL in df else np.nan
	low_lying_rate = df[RISK_LABELS_COL].fillna("").str.contains("low_lying").mean() if RISK_LABELS_COL in df else 0

	st.write(
		f"Analyzing {num_segments} segments across {cities}. "
		f"Average historical rainfall intensity is {avg_rain:.2f} mm/hr. "
		f"About {low_lying_rate*100:.1f}% of filtered segments are tagged low-lying."
	)


###############################################################################
# Animated charts
###############################################################################

def render_vizzu_chart(df: pd.DataFrame) -> None:
	st.markdown("**Animated Risk vs Rainfall**")
	if not VIZZU_AVAILABLE:
		st.caption("Vizzu not available; using Plotly animation.")
		return render_plotly_animation(df)

	chart = VizzuChart()
	chart.animate(data=df[[CITY_COL, RAIN_INT_COL, RETURN_PERIOD_COL]].rename(columns={
		CITY_COL: "City",
		RAIN_INT_COL: "Rainfall",
		RETURN_PERIOD_COL: "ReturnPeriod",
	}))
	chart.animate(
		{
			"config": {
				"x": "ReturnPeriod",
				"y": "Rainfall",
				"color": "City",
				"geometry": "circle",
				"title": "Rainfall vs Return Period by City",
			},
		}
	)
	st.plotly_chart(use_container_width=True, figure=render_plotly_scatter(df))
	# Also show Vizzu if available
	chart.show()


def render_plotly_scatter(df: pd.DataFrame) -> go.Figure:
	cols = [c for c in [RETURN_PERIOD_COL, RAIN_INT_COL, CITY_COL] if c in df]
	if len(cols) < 3:
		return go.Figure()
	fig = px.scatter(
		df,
		x=RETURN_PERIOD_COL,
		y=RAIN_INT_COL,
		color=CITY_COL,
		hover_data=["segment_id", RISK_LABELS_COL] if RISK_LABELS_COL in df else ["segment_id"],
		render_mode="webgl",
	)
	fig.update_layout(margin=dict(l=10, r=10, t=30, b=10), height=400)
	return fig


def render_plotly_animation(df: pd.DataFrame) -> None:
	# Build a synthetic time from event tags for animation frames
	dates = extract_event_dates(df)
	if not dates:
		st.plotly_chart(render_plotly_scatter(df), use_container_width=True)
		return
	
	# Expand rows across dates they include to build frames
	expanded_rows = []
	for _, row in df.iterrows():
		labels = str(row.get(RISK_LABELS_COL, ""))
		row_dates = [d for d in dates if f"event_{d}" in labels] or ["NoEvent"]
		for d in row_dates:
			new_row = row.copy()
			new_row["frame_date"] = d
			expanded_rows.append(new_row)
	df_anim = pd.DataFrame(expanded_rows)

	fig = px.scatter(
		df_anim,
		x=RETURN_PERIOD_COL if RETURN_PERIOD_COL in df_anim else None,
		y=RAIN_INT_COL if RAIN_INT_COL in df_anim else None,
		color=CITY_COL if CITY_COL in df_anim else None,
		animation_frame="frame_date",
		hover_data=["segment_id", RISK_LABELS_COL] if RISK_LABELS_COL in df_anim else ["segment_id"],
		render_mode="webgl",
	)
	fig.update_layout(margin=dict(l=10, r=10, t=30, b=10), height=420)
	st.plotly_chart(fig, use_container_width=True)


###############################################################################
# 3D Map with pydeck
###############################################################################

def build_pydeck_map(df: pd.DataFrame) -> pdk.Deck:
	if df.empty or LAT_COL not in df or LON_COL not in df:
		return pdk.Deck()

	view_state = pdk.ViewState(
		latitude=float(df[LAT_COL].mean()),
		longitude=float(df[LON_COL].mean()),
		zoom=6,
		pitch=45,
		bearing=0,
	)

	# Elevation via ColumnLayer; color by risk tag presence
	low_lying_mask = df[RISK_LABELS_COL].fillna("").str.contains("low_lying") if RISK_LABELS_COL in df else pd.Series(False, index=df.index)
	# Build per-row RGBA colors to avoid numpy broadcasting issues
	df = df.copy()
	colors = [[220, 38, 38, 180] if is_low else [2, 132, 199, 180] for is_low in low_lying_mask.tolist()]
	df["fill_color"] = colors
	# Precompute elevation scaling; pydeck expects a column name or callable, not an expression string
	if ELEV_COL in df:
		df["elevation_scaled"] = pd.to_numeric(df[ELEV_COL], errors="coerce").fillna(0) * 1000
	else:
		df["elevation_scaled"] = 0

	column_layer = pdk.Layer(
		"ColumnLayer",
		data=df,
		get_position=[LON_COL, LAT_COL],
		get_elevation="elevation_scaled",
		get_fill_color="fill_color",
		pickable=True,
		auto_highlight=True,
		radius=2000,
	)

	# IconLayer for storm drains
	icon_url = "https://raw.githubusercontent.com/visgl/deck.gl-data/master/website/icon-atlas.png"
	icon_mapping = {
		"marker": {
			"x": 128,
			"y": 0,
			"width": 128,
			"height": 128,
			"mask": True,
		},
	}

	icon_data = df.copy()
	icon_data["icon"] = "marker"
	icon_layer = pdk.Layer(
		"IconLayer",
		data=icon_data,
		get_icon="icon",
		get_size=3,
		size_scale=10,
		get_position=[LON_COL, LAT_COL],
		icon_atlas=icon_url,
		icon_mapping=icon_mapping,
		pickable=False,
	)

	tooltip = {
		"html": "<b>{segment_id}</b><br/>City: {city_name}<br/>Rain: {historical_rainfall_intensity_mm_hr} mm/hr",
		"style": {"backgroundColor": "#111827", "color": "#e5e7eb"},
	}

	return pdk.Deck(layers=[column_layer, icon_layer], initial_view_state=view_state, tooltip=tooltip)


###############################################################################
# Exports
###############################################################################

def render_exports(df: pd.DataFrame, last_fig: Optional[go.Figure]) -> None:
	st.subheader("Export")
	csv_bytes = df.to_csv(index=False).encode("utf-8")
	st.download_button("Download filtered CSV", csv_bytes, file_name="filtered_flood_data.csv", mime="text/csv")

	if last_fig is not None:
		try:
			img_bytes = last_fig.to_image(format="png", scale=2)  # requires kaleido
			st.download_button(
				"Download chart PNG",
				img_bytes,
				file_name="chart.png",
				mime="image/png",
			)
		except Exception:
			st.caption("Install 'kaleido' to enable PNG export: pip install -U kaleido")


###############################################################################
# Comparison views
###############################################################################

def render_comparison(df: pd.DataFrame) -> None:
	st.subheader("Compare Cities / Events")
	cities = sorted(df[CITY_COL].unique().tolist()) if not df.empty else []
	col1, col2 = st.columns(2)
	with col1:
		c1 = st.selectbox("Left city", options=cities, index=0 if cities else None, key="cmp_left")
	with col2:
		c2 = st.selectbox("Right city", options=cities, index=1 if len(cities) > 1 else 0, key="cmp_right")

	if not c1 or not c2:
		st.info("Select two cities to compare.")
		return

	df1 = df[df[CITY_COL] == c1]
	df2 = df[df[CITY_COL] == c2]

	col1, col2 = st.columns(2)
	with col1:
		st.markdown(f"**{c1}**")
		st.plotly_chart(render_plotly_scatter(df1), use_container_width=True)
	with col2:
		st.markdown(f"**{c2}**")
		st.plotly_chart(render_plotly_scatter(df2), use_container_width=True)


###############################################################################
# Weather API stub
###############################################################################
@st.cache_data(ttl=1800)
def fetch_weather(lat: float, lon: float) -> Optional[dict]:
	try:
		url = (
			"https://api.open-meteo.com/v1/forecast?latitude="
			f"{lat}&longitude={lon}&hourly=precipitation,weathercode&past_days=1"
		)
		resp = requests.get(url, timeout=10)
		if resp.status_code == 200:
			return resp.json()
		return None
	except Exception:
		return None


def render_weather(df: pd.DataFrame) -> None:
	st.subheader("Live Weather (Open-Meteo)")
	if df.empty:
		st.info("Apply filters to select a location.")
		return
	row = df.iloc[0]
	lat, lon = float(row[LAT_COL]), float(row[LON_COL])
	data = fetch_weather(lat, lon)
	if not data:
		st.caption("Weather unavailable right now.")
		return
	st.json({
		"lat": lat,
		"lon": lon,
		"latest_precip_mm": data.get("hourly", {}).get("precipitation", [None])[-1],
		"weathercode": data.get("hourly", {}).get("weathercode", [None])[-1],
	})


###############################################################################
# Comments & Sharing
###############################################################################

def render_comments() -> None:
	st.subheader("Comments")
	if "comments" not in st.session_state:
		st.session_state["comments"] = []
	name = st.text_input("Your name")
	comment = st.text_area("Your feedback or insight")
	if st.button("Post"):
		if name and comment:
			st.session_state["comments"].append({"name": name, "comment": comment, "ts": time.time()})
			st.success("Comment posted")
		else:
			st.warning("Please add a name and comment.")
	for c in reversed(st.session_state["comments"]):
		st.markdown(f"**{c['name']}**: {c['comment']}")


def render_sharing() -> None:
	st.subheader("Share")
	share_text = "Exploring Urban Pluvial Flood Risk with this interactive dashboard!"
	st.markdown(
		f"[Share on Twitter](https://twitter.com/intent/tweet?text={share_text}) | "
		f"[Share on LinkedIn](https://www.linkedin.com/shareArticle?mini=true&url=https://example.com&title=Flood%20Risk%20Dashboard)"
	)


###############################################################################
# Main App
###############################################################################

def main() -> None:
	st.set_page_config(page_title=APP_TITLE, page_icon="🌧️", layout="wide")
	inject_css()
	st.title(APP_TITLE)
	st.caption("Hackathon-ready: animated charts, 3D terrain map, exports, live weather, comparisons, and more.")

	df = load_data(CSV_PATH)
	if df.empty:
		st.stop()

	filtered = sidebar_filters(df)

	# KPI Row
	kpi1, kpi2, kpi3, kpi4 = st.columns(4)
	with kpi1:
		st.metric("Segments", value=f"{len(filtered):,}")
	with kpi2:
		st.metric("Avg Rain (mm/hr)", value=f"{filtered[RAIN_INT_COL].mean():.2f}" if RAIN_INT_COL in filtered and not filtered.empty else "-")
	with kpi3:
		pct_low = filtered[RISK_LABELS_COL].fillna("").str.contains("low_lying").mean()*100 if RISK_LABELS_COL in filtered and not filtered.empty else 0
		st.metric("Low-lying %", value=f"{pct_low:.1f}%")
	with kpi4:
		st.metric("Cities", value=filtered[CITY_COL].nunique() if CITY_COL in filtered else 0)

	# Tabs for main content
	overview_tab, charts_tab, map_tab, compare_tab, weather_tab, export_tab, collab_tab = st.tabs([
		"Overview", "Charts", "Map", "Compare", "Weather", "Export", "Collab"
	])

	with overview_tab:
		with st.spinner("Generating insights..."):
			render_narrative(filtered)

	with charts_tab:
		with st.spinner("Animating charts..."):
			last_fig: Optional[go.Figure] = None
			with st.expander("Animated charts", expanded=True):
				if VIZZU_AVAILABLE:
					try:
						render_vizzu_chart(filtered)
					except Exception:
						last_fig = render_plotly_scatter(filtered)
						st.plotly_chart(last_fig, use_container_width=True)
				else:
					last_fig = render_plotly_scatter(filtered)
					st.plotly_chart(last_fig, use_container_width=True)
					st.caption("Tip: Install Vizzu for richer animations: pip install streamlit-vizzu")

	with map_tab:
		with st.spinner("Drawing 3D map..."):
			st.subheader("3D Map")
			deck = build_pydeck_map(filtered)
			st.pydeck_chart(deck, use_container_width=True)

	with compare_tab:
		with st.spinner("Preparing comparison..."):
			render_comparison(filtered)

	with weather_tab:
		with st.spinner("Fetching weather..."):
			render_weather(filtered)

	with export_tab:
		with st.spinner("Preparing downloads..."):
			# Use a minimal figure for export if none from charts tab
			placeholder_fig = render_plotly_scatter(filtered)
			render_exports(filtered, placeholder_fig)

	with collab_tab:
		with st.spinner("Loading collaboration tools..."):
			with st.expander("Collaboration", expanded=True):
				render_comments()
				render_sharing()


if __name__ == "__main__":
	main()
