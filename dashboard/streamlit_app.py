import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import seaborn as sns
import matplotlib.pyplot as plt
from datetime import datetime
import sys
import os

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from data_processing import FloodRiskDataProcessor
from visualization import FloodRiskVisualizer, create_risk_hotspot_map

# Page configuration
st.set_page_config(
    page_title="Urban Flood Risk Analysis Dashboard",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #ff7f0e;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .insight-box {
        background-color: #e8f4fd;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #1f77b4;
        margin: 1rem 0;
    }
    .risk-high {
        color: #d62728;
        font-weight: bold;
    }
    .risk-medium {
        color: #ff7f0e;
        font-weight: bold;
    }
    .risk-low {
        color: #2ca02c;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_and_process_data():
    """Load and process the flood risk data"""
    processor = FloodRiskDataProcessor()
    
    # Try to load real data first
    real_data_paths = [
        'urban_pluvial_flood_risk_cleaned.csv',
        '../urban_pluvial_flood_risk_cleaned.csv',
        'data/urban_pluvial_flood_risk_cleaned.csv'
    ]
    
    for path in real_data_paths:
        try:
            df_raw = pd.read_csv(path)
            st.success("✅ Real urban flood risk dataset loaded successfully!")
            df_processed = processor.process_real_dataset(df_raw)
            df_final, quality_report = processor.prepare_for_analysis(df=df_processed)
            return df_final, quality_report
        except FileNotFoundError:
            continue
    
    # Fallback to sample data
    df = processor.create_sample_dataset(n_samples=5000)
    st.info("📊 Using sample dataset for demonstration")
    df_processed, quality_report = processor.prepare_for_analysis(df=df)
    return df_processed, quality_report

def main():
    # Header
    st.markdown('<h1 class="main-header">🌊 Urban Flood Risk Analysis Dashboard</h1>', 
                unsafe_allow_html=True)
    
    st.markdown("""
    **Global Urban Resilience Consortium - Data Analysis Platform**
    
    This dashboard analyzes urban pluvial (rainfall-driven) flood risk data from global cities to support 
    data-driven mitigation strategies for urban planners, civil engineers, and municipal agencies.
    """)
    
    # Sidebar
    st.sidebar.title("🎛️ Dashboard Controls")
    st.sidebar.markdown("---")
    
    # Load data
    with st.spinner("Loading and processing flood risk data..."):
        df, quality_report = load_and_process_data()
    
    # Sidebar filters
    st.sidebar.subheader("🔍 Data Filters")
    
    # City filter
    if 'city' in df.columns:
        cities = ['All'] + sorted(df['city'].unique().tolist())
        selected_cities = st.sidebar.multiselect(
            "Select Cities", 
            options=cities,
            default=['All']
        )
        
        if 'All' not in selected_cities and selected_cities:
            df_filtered = df[df['city'].isin(selected_cities)]
        else:
            df_filtered = df
    else:
        df_filtered = df
    
    # Risk level filter
    risk_levels = ['All'] + sorted(df['flood_risk_level'].unique().tolist())
    selected_risks = st.sidebar.multiselect(
        "Select Risk Levels",
        options=risk_levels,
        default=['All']
    )
    
    if 'All' not in selected_risks and selected_risks:
        df_filtered = df_filtered[df_filtered['flood_risk_level'].isin(selected_risks)]
    
    # Analysis type
    st.sidebar.subheader("📊 Analysis Type")
    analysis_type = st.sidebar.radio(
        "Choose Analysis",
        ["Overview", "Risk Analysis", "Infrastructure Analysis", "City Comparison", "Policy Simulation"]
    )
    
    # Main content based on selection
    if analysis_type == "Overview":
        show_overview(df_filtered, quality_report)
    elif analysis_type == "Risk Analysis":
        show_risk_analysis(df_filtered)
    elif analysis_type == "Infrastructure Analysis":
        show_infrastructure_analysis(df_filtered)
    elif analysis_type == "City Comparison":
        show_city_comparison(df_filtered)
    elif analysis_type == "Policy Simulation":
        show_policy_simulation(df_filtered)

def show_overview(df, quality_report):
    """Display overview dashboard"""
    st.markdown('<h2 class="sub-header">📋 Data Overview & Quality Assessment</h2>', 
                unsafe_allow_html=True)
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Segments", f"{len(df):,}")
    
    with col2:
        if 'city' in df.columns:
            st.metric("Cities Analyzed", df['city'].nunique())
        else:
            st.metric("Cities Analyzed", "N/A")
    
    with col3:
        high_risk_count = len(df[df['flood_risk_level'].isin(['high', 'very_high'])])
        high_risk_pct = (high_risk_count / len(df)) * 100
        st.metric("High Risk Areas", f"{high_risk_pct:.1f}%")
    
    with col4:
        avg_elevation = df['elevation_m'].mean()
        st.metric("Avg Elevation", f"{avg_elevation:.1f}m")
    
    # Data quality summary
    st.subheader("📊 Data Quality Summary")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Missing values
        missing_summary = pd.DataFrame({
            'Column': quality_report['missing_values']['missing_percentage'].keys(),
            'Missing %': [f"{v:.1f}%" for v in quality_report['missing_values']['missing_percentage'].values()]
        })
        
        if missing_summary['Missing %'].apply(lambda x: float(x.replace('%', ''))).sum() > 0:
            st.dataframe(missing_summary[missing_summary['Missing %'] != '0.0%'])
        else:
            st.success("✅ No missing values detected!")
    
    with col2:
        # Duplicates and outliers
        dup_pct = quality_report['duplicates']['duplicate_percentage']
        st.write(f"**Duplicates:** {dup_pct:.2f}%")
        
        outlier_summary = sum([data['count'] for data in quality_report['outliers'].values()])
        outlier_pct = (outlier_summary / len(df)) * 100
        st.write(f"**Outliers:** {outlier_pct:.2f}%")
    
    # Risk distribution
    st.subheader("🎯 Flood Risk Distribution")
    
    # Create risk distribution chart
    risk_counts = df['flood_risk_level'].value_counts()
    
    fig = px.pie(
        values=risk_counts.values,
        names=risk_counts.index,
        title="Distribution of Flood Risk Levels",
        color_discrete_map={
            'low': '#2ca02c',
            'medium': '#ff7f0e', 
            'high': '#d62728',
            'very_high': '#8b0000'
        }
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Geographic distribution if available
    if all(col in df.columns for col in ['latitude', 'longitude']):
        st.subheader("🗺️ Geographic Risk Distribution")
        
        map_fig = create_risk_hotspot_map(df)
        if map_fig:
            st.plotly_chart(map_fig, use_container_width=True)

def show_risk_analysis(df):
    """Enhanced risk analysis dashboard with comprehensive visualizations"""
    st.markdown('<h2 class="sub-header">⚠️ Enhanced Flood Risk Analysis</h2>', 
                unsafe_allow_html=True)
    
    # Enhanced Key Metrics
    st.subheader("🎯 Risk Assessment Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_segments = len(df)
    high_risk_segments = len(df[df['flood_risk_level'].isin(['high', 'very_high'])])
    cities_count = df['city'].nunique() if 'city' in df.columns else 0
    avg_elevation = df['elevation_m'].mean()
    
    with col1:
        st.metric(
            label="Total Urban Segments",
            value=f"{total_segments:,}",
            delta=f"Across {cities_count} cities"
        )
    
    with col2:
        st.metric(
            label="High Risk Areas", 
            value=f"{high_risk_segments:,}",
            delta=f"{high_risk_segments/total_segments*100:.1f}% of total"
        )
    
    with col3:
        avg_drainage = df['drainage_density_km_km2'].mean()
        st.metric(
            label="Avg Drainage Density",
            value=f"{avg_drainage:.2f} km/km²",
            delta=f"±{df['drainage_density_km_km2'].std():.2f}"
        )
    
    with col4:
        investment_needed = high_risk_segments * 2_000_000
        st.metric(
            label="Investment Priority",
            value=f"${investment_needed/1e9:.1f}B",
            delta="Infrastructure upgrade"
        )

    # Enhanced Risk Distribution
    st.subheader("📊 Comprehensive Risk Distribution")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Enhanced pie chart
        risk_counts = df['flood_risk_level'].value_counts()
        fig_pie = px.pie(
            values=risk_counts.values,
            names=risk_counts.index,
            title="Global Urban Flood Risk Distribution",
            color_discrete_map={
                'low': '#2E8B57',
                'medium': '#FFD700',
                'high': '#FF6347',
                'very_high': '#8B0000'
            },
            hole=0.4
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        fig_pie.update_layout(
            annotations=[dict(text='Risk<br>Levels', x=0.5, y=0.5, font_size=16, showarrow=False)]
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        # City risk ranking
        if 'city' in df.columns:
            city_risk = df.groupby('city')['flood_risk_level'].apply(
                lambda x: (x.isin(['high', 'very_high'])).mean() * 100
            ).sort_values(ascending=False).head(15)
            
            fig_bar = px.bar(
                x=city_risk.values,
                y=city_risk.index,
                orientation='h',
                title="Cities by High Risk Percentage",
                labels={'x': 'High Risk Percentage (%)', 'y': 'City'},
                color=city_risk.values,
                color_continuous_scale='Reds',
                text=city_risk.values.round(1)
            )
            fig_bar.update_traces(texttemplate='%{text}%', textposition='outside')
            fig_bar.update_layout(height=500)
            st.plotly_chart(fig_bar, use_container_width=True)

    # Geographic Risk Analysis
    st.subheader("� Geographic Risk Hotspots")
    
    if all(col in df.columns for col in ['latitude', 'longitude']):
        # Interactive risk map
        map_sample = df.sample(min(1500, len(df)))
        
        fig_map = px.scatter_mapbox(
            map_sample,
            lat='latitude',
            lon='longitude',
            color='flood_risk_level',
            size='ponding_frequency_per_year',
            hover_data=['city', 'elevation_m', 'drainage_density_km_km2'] if 'city' in df.columns else ['elevation_m', 'drainage_density_km_km2'],
            color_discrete_map={
                'low': '#2E8B57',
                'medium': '#FFD700',
                'high': '#FF6347',
                'very_high': '#8B0000'
            },
            mapbox_style='open-street-map',
            title='Global Urban Flood Risk Hotspots',
            zoom=1,
            height=600
        )
        st.plotly_chart(fig_map, use_container_width=True)
        
        # Regional analysis if cities available
        if 'city' in df.columns:
            st.subheader("🌏 Regional Risk Analysis")
            
            # Simple regional grouping
            region_mapping = {
                'Asia': ['Chennai, India', 'Delhi, India', 'Mumbai, India', 'Bangkok, Thailand', 'Singapore', 'Jakarta, Indonesia'],
                'Europe': ['Amsterdam, Netherlands', 'Paris, France', 'Rome, Italy'],
                'North America': ['New Orleans, USA', 'Miami, USA', 'Vancouver, Canada'],
                'Africa': ['Nairobi, Kenya', 'Durban, South Africa'],
                'Oceania': ['Sydney, Australia']
            }
            
            # Create reverse mapping
            city_to_region = {}
            for region, cities in region_mapping.items():
                for city in cities:
                    if city in df['city'].values:
                        city_to_region[city] = region
            
            df_temp = df.copy()
            df_temp['region'] = df_temp['city'].map(city_to_region)
            
            if df_temp['region'].notna().any():
                regional_risk = df_temp.groupby('region')['flood_risk_level'].apply(
                    lambda x: (x.isin(['high', 'very_high'])).mean() * 100
                ).sort_values(ascending=False)
                
                fig_region = px.bar(
                    x=regional_risk.index,
                    y=regional_risk.values,
                    title="Regional Flood Risk Comparison",
                    labels={'x': 'Region', 'y': 'High Risk Percentage (%)'},
                    color=regional_risk.values,
                    color_continuous_scale='Reds'
                )
                st.plotly_chart(fig_region, use_container_width=True)

    # Advanced Infrastructure Analysis
    st.subheader("🏗️ Infrastructure vs Risk Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Elevation vs Drainage Performance
        fig_scatter = px.scatter(
            df.sample(min(2000, len(df))),
            x='elevation_m',
            y='drainage_density_km_km2',
            color='flood_risk_level',
            size='ponding_frequency_per_year',
            hover_data=['city'] if 'city' in df.columns else None,
            color_discrete_map={
                'low': '#2E8B57',
                'medium': '#FFD700',
                'high': '#FF6347',
                'very_high': '#8B0000'
            },
            title='Elevation vs Drainage Infrastructure',
            labels={
                'elevation_m': 'Elevation (meters)',
                'drainage_density_km_km2': 'Drainage Density (km/km²)'
            }
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
    
    with col2:
        # Risk factor correlation heatmap
        numeric_cols = ['elevation_m', 'drainage_density_km_km2', 'rainfall_intensity_mm_h', 'ponding_frequency_per_year']
        available_cols = [col for col in numeric_cols if col in df.columns]
        
        if len(available_cols) > 2:
            corr_matrix = df[available_cols].corr()
            
            fig_corr = px.imshow(
                corr_matrix,
                labels=dict(color="Correlation"),
                title="Risk Factor Correlation Matrix",
                color_continuous_scale='RdBu',
                aspect='auto'
            )
            fig_corr.update_traces(text=corr_matrix.round(2).values, texttemplate="%{text}")
            st.plotly_chart(fig_corr, use_container_width=True)

    # Investment Priority Analysis
    st.subheader("� Investment Priority Analysis")
    
    # Calculate priority metrics
    high_risk_mask = df['flood_risk_level'].isin(['high', 'very_high'])
    poor_drainage_mask = df['drainage_density_km_km2'] < df['drainage_density_km_km2'].quantile(0.25)
    low_elevation_mask = df['elevation_m'] < df['elevation_m'].quantile(0.25)
    
    priority_segments = df[high_risk_mask & poor_drainage_mask]
    critical_segments = df[high_risk_mask & poor_drainage_mask & low_elevation_mask]
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="Priority Areas",
            value=f"{len(priority_segments):,}",
            delta=f"{len(priority_segments)/len(df)*100:.1f}% of total"
        )
    
    with col2:
        st.metric(
            label="Critical Areas",
            value=f"{len(critical_segments):,}",
            delta="High risk + poor drainage + low elevation"
        )
    
    with col3:
        total_investment = len(priority_segments) * 2_000_000
        damage_prevented = len(priority_segments) * 5_000_000
        roi = damage_prevented / total_investment if total_investment > 0 else 0
        st.metric(
            label="Expected ROI",
            value=f"{roi:.1f}x",
            delta=f"${total_investment/1e9:.1f}B investment"
        )

    # Enhanced insights
    st.subheader("💡 Enhanced Risk Insights")
    
    # Calculate detailed insights
    low_elevation_high_risk = df[low_elevation_mask & high_risk_mask]
    high_density_risk = df[(df.get('population_density_per_km2', pd.Series()).fillna(0) > 
                           df.get('population_density_per_km2', pd.Series()).fillna(0).quantile(0.75)) &
                          high_risk_mask] if 'population_density_per_km2' in df.columns else pd.DataFrame()
    
    avg_elevation_high_risk = df[high_risk_mask]['elevation_m'].mean()
    avg_drainage_high_risk = df[high_risk_mask]['drainage_density_km_km2'].mean()
    avg_ponding_high_risk = df[high_risk_mask]['ponding_frequency_per_year'].mean()
    
    st.markdown(f"""
    <div class="insight-box">
    <h4>🔍 Comprehensive Analysis Insights:</h4>
    <ul>
        <li><span class="risk-high">Critical Infrastructure Gaps:</span> {len(priority_segments):,} segments ({len(priority_segments)/len(df)*100:.1f}%) need immediate infrastructure investment</li>
        <li><span class="risk-high">Elevation Risk Factor:</span> {len(low_elevation_high_risk):,} segments ({len(low_elevation_high_risk)/len(df)*100:.1f}%) are both low-elevation and high-risk</li>
        <li><span class="risk-medium">High-Risk Area Characteristics:</span> Avg elevation: {avg_elevation_high_risk:.1f}m, Avg drainage: {avg_drainage_high_risk:.2f} km/km²</li>
        <li><span class="risk-medium">Ponding Frequency:</span> High-risk areas average {avg_ponding_high_risk:.1f} ponding events per year</li>
        <li><span class="risk-low">Investment Impact:</span> ${total_investment/1e9:.1f}B investment could prevent ${damage_prevented/1e9:.1f}B in flood damages</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

def show_infrastructure_analysis(df):
    """Display infrastructure analysis dashboard"""
    st.markdown('<h2 class="sub-header">🏗️ Infrastructure Analysis</h2>', 
                unsafe_allow_html=True)
    
    # Drainage infrastructure analysis
    st.subheader("🚰 Drainage Infrastructure Performance")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Drainage density distribution
        fig = px.histogram(
            df,
            x='drainage_density_km_km2',
            nbins=50,
            title="Distribution of Drainage Density",
            color_discrete_sequence=['#4ECDC4']
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Drainage vs Ponding relationship
        fig = px.scatter(
            df,
            x='drainage_density_km_km2',
            y='ponding_frequency_per_year',
            color='flood_risk_level',
            title="Drainage Density vs Ponding Frequency",
            trendline="ols",
            color_discrete_map={
                'low': '#2ca02c',
                'medium': '#ff7f0e', 
                'high': '#d62728',
                'very_high': '#8b0000'
            }
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Infrastructure capacity analysis
    st.subheader("📊 Infrastructure Capacity vs Demand")
    
    # Calculate infrastructure efficiency metrics
    if 'drainage_to_rainfall_ratio' in df.columns:
        fig = px.box(
            df,
            x='flood_risk_level',
            y='drainage_to_rainfall_ratio',
            title="Drainage-to-Rainfall Ratio by Risk Level"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Land use infrastructure analysis
    if 'land_use' in df.columns:
        st.subheader("🏙️ Infrastructure by Land Use Type")
        
        landuse_drainage = df.groupby('land_use')['drainage_density_km_km2'].agg(['mean', 'std']).reset_index()
        
        fig = px.bar(
            landuse_drainage,
            x='land_use',
            y='mean',
            error_y='std',
            title="Average Drainage Density by Land Use Type",
            color='land_use'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Infrastructure recommendations
    st.subheader("🎯 Infrastructure Improvement Priorities")
    
    # Identify areas needing infrastructure improvement
    poor_drainage = df[df['drainage_density_km_km2'] < df['drainage_density_km_km2'].quantile(0.25)]
    high_ponding = df[df['ponding_frequency_per_year'] > df['ponding_frequency_per_year'].quantile(0.75)]
    
    priority_areas = df[
        (df['drainage_density_km_km2'] < df['drainage_density_km_km2'].quantile(0.25)) &
        (df['ponding_frequency_per_year'] > df['ponding_frequency_per_year'].quantile(0.75))
    ]
    
    st.markdown(f"""
    <div class="insight-box">
    <h4>🔧 Infrastructure Priorities:</h4>
    <ul>
        <li><span class="risk-high">Critical Areas:</span> {len(priority_areas)} segments need immediate drainage improvements</li>
        <li><span class="risk-medium">Poor Drainage:</span> {len(poor_drainage)} segments have below-average drainage density</li>
        <li><span class="risk-medium">High Ponding:</span> {len(high_ponding)} segments experience frequent ponding</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

def show_city_comparison(df):
    """Display city comparison analysis"""
    if 'city' not in df.columns:
        st.warning("City data not available for comparison analysis")
        return
    
    st.markdown('<h2 class="sub-header">🌍 City Comparison Analysis</h2>', 
                unsafe_allow_html=True)
    
    # City selection for detailed comparison
    st.subheader("🎯 Select Cities for Comparison")
    cities = st.multiselect(
        "Choose cities to compare:",
        options=sorted(df['city'].unique()),
        default=sorted(df['city'].unique())[:4]  # Default to first 4 cities
    )
    
    if not cities:
        st.warning("Please select at least one city for comparison")
        return
    
    city_df = df[df['city'].isin(cities)]
    
    # City metrics comparison
    st.subheader("📊 Key Metrics Comparison")
    
    # Calculate city-level aggregations
    city_metrics = city_df.groupby('city').agg({
        'elevation_m': 'mean',
        'drainage_density_km_km2': 'mean',
        'rainfall_intensity_mm_h': 'mean',
        'population_density_per_km2': 'mean',
        'ponding_frequency_per_year': 'mean'
    }).round(2)
    
    # Add risk percentage
    high_risk_by_city = city_df[city_df['flood_risk_level'].isin(['high', 'very_high'])].groupby('city').size()
    total_by_city = city_df.groupby('city').size()
    city_metrics['high_risk_percentage'] = (high_risk_by_city / total_by_city * 100).fillna(0).round(1)
    
    # Display metrics table
    st.dataframe(city_metrics, use_container_width=True)
    
    # Visual comparisons
    col1, col2 = st.columns(2)
    
    with col1:
        # Risk distribution by city
        risk_by_city = pd.crosstab(city_df['city'], city_df['flood_risk_level'], normalize='index') * 100
        
        fig = px.bar(
            risk_by_city.reset_index(),
            x='city',
            y=['low', 'medium', 'high', 'very_high'],
            title="Risk Distribution by City (%)",
            color_discrete_map={
                'low': '#2ca02c',
                'medium': '#ff7f0e', 
                'high': '#d62728',
                'very_high': '#8b0000'
            }
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Average elevation by city
        fig = px.bar(
            city_metrics.reset_index(),
            x='city',
            y='elevation_m',
            title="Average Elevation by City",
            color='elevation_m',
            color_continuous_scale='viridis'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Detailed city comparison radar chart
    st.subheader("🕸️ Multi-Dimensional City Comparison")
    
    # Normalize metrics for radar chart
    metrics_for_radar = ['elevation_m', 'drainage_density_km_km2', 'rainfall_intensity_mm_h', 'high_risk_percentage']
    available_metrics = [m for m in metrics_for_radar if m in city_metrics.columns]
    
    if len(available_metrics) >= 3:
        from sklearn.preprocessing import MinMaxScaler
        scaler = MinMaxScaler()
        
        normalized_data = pd.DataFrame(
            scaler.fit_transform(city_metrics[available_metrics]),
            columns=available_metrics,
            index=city_metrics.index
        )
        
        fig = go.Figure()
        
        for city in cities:
            if city in normalized_data.index:
                fig.add_trace(go.Scatterpolar(
                    r=normalized_data.loc[city].values,
                    theta=available_metrics,
                    fill='toself',
                    name=city
                ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 1]
                )),
            showlegend=True,
            title="Normalized City Comparison (0-1 scale)"
        )
        
        st.plotly_chart(fig, use_container_width=True)

def show_policy_simulation(df):
    """Display policy simulation analysis"""
    st.markdown('<h2 class="sub-header">🎛️ Policy Impact Simulation</h2>', 
                unsafe_allow_html=True)
    
    st.markdown("""
    Use the controls below to simulate the impact of different flood mitigation policies 
    and infrastructure improvements on urban flood risk.
    """)
    
    # Policy simulation controls
    st.subheader("🎯 Policy Scenarios")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Infrastructure Improvements")
        drainage_improvement = st.slider(
            "Drainage Infrastructure Improvement (%)",
            min_value=0, max_value=100, value=20, step=5
        )
        
        infrastructure_investment = st.selectbox(
            "Investment Priority",
            ["High-risk areas only", "Citywide", "Low-elevation areas", "High-density areas"]
        )
    
    with col2:
        st.subheader("Land Use Planning")
        green_space_increase = st.slider(
            "Green Space Increase (%)",
            min_value=0, max_value=50, value=10, step=5
        )
        
        development_restrictions = st.checkbox("Restrict development in flood-prone areas")
    
    # Climate scenario
    st.subheader("🌦️ Climate Change Scenario")
    rainfall_increase = st.slider(
        "Future Rainfall Intensity Increase (%)",
        min_value=0, max_value=50, value=15, step=5
    )
    
    # Simulate policy impact
    if st.button("🚀 Run Policy Simulation"):
        with st.spinner("Running policy impact simulation..."):
            # Create simulation scenarios
            df_baseline = df.copy()
            df_improved = df.copy()
            
            # Apply improvements
            if infrastructure_investment == "High-risk areas only":
                high_risk_mask = df_improved['flood_risk_level'].isin(['high', 'very_high'])
                df_improved.loc[high_risk_mask, 'drainage_density_km_km2'] *= (1 + drainage_improvement/100)
            else:
                df_improved['drainage_density_km_km2'] *= (1 + drainage_improvement/100)
            
            # Apply climate change
            df_improved['rainfall_intensity_mm_h'] *= (1 + rainfall_increase/100)
            
            # Simplified risk recalculation (in practice, this would be more sophisticated)
            def recalculate_risk(row):
                risk_score = 0
                
                # Elevation factor (lower = higher risk)
                if row['elevation_m'] < 20:
                    risk_score += 3
                elif row['elevation_m'] < 50:
                    risk_score += 2
                else:
                    risk_score += 1
                
                # Drainage factor
                if row['drainage_density_km_km2'] > 2:
                    risk_score -= 1
                elif row['drainage_density_km_km2'] < 1:
                    risk_score += 1
                
                # Rainfall factor
                if row['rainfall_intensity_mm_h'] > 20:
                    risk_score += 2
                elif row['rainfall_intensity_mm_h'] > 10:
                    risk_score += 1
                
                # Map to risk categories
                if risk_score <= 2:
                    return 'low'
                elif risk_score <= 4:
                    return 'medium'
                elif risk_score <= 6:
                    return 'high'
                else:
                    return 'very_high'
            
            df_improved['simulated_risk'] = df_improved.apply(recalculate_risk, axis=1)
            
            # Display results
            st.subheader("📊 Simulation Results")
            
            # Compare risk distributions
            baseline_risk = df_baseline['flood_risk_level'].value_counts(normalize=True) * 100
            improved_risk = df_improved['simulated_risk'].value_counts(normalize=True) * 100
            
            comparison_df = pd.DataFrame({
                'Baseline': baseline_risk,
                'After Improvements': improved_risk
            }).fillna(0)
            
            fig = px.bar(
                comparison_df.reset_index(),
                x='index',
                y=['Baseline', 'After Improvements'],
                title="Risk Distribution: Before vs After Policy Implementation",
                barmode='group',
                labels={'index': 'Risk Level', 'value': 'Percentage (%)'}
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Calculate impact metrics
            baseline_high_risk = baseline_risk.get('high', 0) + baseline_risk.get('very_high', 0)
            improved_high_risk = improved_risk.get('high', 0) + improved_risk.get('very_high', 0)
            risk_reduction = baseline_high_risk - improved_high_risk
            
            # Display impact summary
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric(
                    "High Risk Reduction",
                    f"{risk_reduction:.1f}%",
                    delta=f"{-risk_reduction:.1f}%" if risk_reduction > 0 else None
                )
            
            with col2:
                cost_estimate = (drainage_improvement * 1000000 + 
                               green_space_increase * 500000)  # Simplified cost model
                st.metric("Estimated Cost", f"${cost_estimate:,.0f}")
            
            with col3:
                if risk_reduction > 0:
                    roi = (risk_reduction * 100000) / cost_estimate  # Simplified benefit calculation
                    st.metric("ROI Estimate", f"{roi:.2f}x")

if __name__ == "__main__":
    main()