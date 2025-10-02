#!/usr/bin/env python
"""
Enhanced Urban Flood Risk Analysis with Real Data
=================================================

This script demonstrates advanced analysis capabilities using the real urban flood risk dataset.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from data_processing import FloodRiskDataProcessor
from visualization import FloodRiskVisualizer
import warnings
warnings.filterwarnings('ignore')

def main():
    print("🌊 ENHANCED URBAN FLOOD RISK ANALYSIS")
    print("=" * 60)
    print("Analysis of Real Global Urban Flood Risk Data")
    print()
    
    # Initialize processors
    processor = FloodRiskDataProcessor()
    visualizer = FloodRiskVisualizer()
    
    # Load real dataset
    try:
        df_raw = pd.read_csv('urban_pluvial_flood_risk_cleaned.csv')
        print(f"✅ Real dataset loaded: {df_raw.shape}")
        df = processor.process_real_dataset(df_raw)
        df_enhanced = processor.engineer_features(df)
    except FileNotFoundError:
        print("❌ Real dataset not found, using sample data")
        df_enhanced = processor.create_sample_dataset(3000)
    
    print(f"📊 Analysis Dataset: {df_enhanced.shape[0]:,} segments, {df_enhanced['city'].nunique()} cities")
    print()
    
    # Advanced Geographic Analysis
    print("🌍 ADVANCED GEOGRAPHIC ANALYSIS")
    print("-" * 50)
    
    # Create geographic risk hotspot visualization
    if all(col in df_enhanced.columns for col in ['latitude', 'longitude']):
        print("📍 Creating geographic risk hotspot map...")
        
        # Interactive map with risk levels
        fig = px.scatter_mapbox(
            df_enhanced.sample(min(1000, len(df_enhanced))),  # Sample for performance
            lat='latitude', lon='longitude',
            color='flood_risk_level',
            size='ponding_frequency_per_year',
            hover_data=['city', 'elevation_m', 'drainage_density_km_km2'],
            color_discrete_map={
                'low': '#2E8B57',
                'medium': '#FFD700', 
                'high': '#FF6347',
                'very_high': '#8B0000'
            },
            mapbox_style='open-street-map',
            title='Global Urban Flood Risk Hotspots',
            height=600
        )
        fig.show()
    
    # Advanced Risk Pattern Analysis
    print("\n🎯 ADVANCED RISK PATTERN ANALYSIS")
    print("-" * 50)
    
    # Multi-dimensional risk analysis
    risk_factors = ['elevation_m', 'drainage_density_km_km2', 'rainfall_intensity_mm_h']
    available_factors = [f for f in risk_factors if f in df_enhanced.columns]
    
    if len(available_factors) >= 2:
        # Create comprehensive correlation analysis
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Risk Distribution by City', 'Elevation vs Drainage',
                           'Risk Factors Correlation', 'Infrastructure Performance'),
            specs=[[{"type": "bar"}, {"type": "scatter"}],
                   [{"type": "heatmap"}, {"type": "box"}]]
        )
        
        # 1. Risk by city
        city_risk = df_enhanced.groupby(['city', 'flood_risk_level']).size().unstack(fill_value=0)
        high_risk_cities = (city_risk.get('high', 0) + city_risk.get('very_high', 0)).sort_values(ascending=False).head(10)
        
        for i, risk_level in enumerate(['low', 'medium', 'high', 'very_high']):
            if risk_level in city_risk.columns:
                fig.add_trace(
                    go.Bar(name=risk_level, 
                          x=high_risk_cities.index[:10], 
                          y=city_risk.loc[high_risk_cities.index[:10], risk_level]),
                    row=1, col=1
                )
        
        # 2. Elevation vs Drainage scatter
        colors = {'low': '#2E8B57', 'medium': '#FFD700', 'high': '#FF6347', 'very_high': '#8B0000'}
        for risk in df_enhanced['flood_risk_level'].unique():
            subset = df_enhanced[df_enhanced['flood_risk_level'] == risk].sample(min(200, len(df_enhanced[df_enhanced['flood_risk_level'] == risk])))
            fig.add_trace(
                go.Scatter(x=subset['elevation_m'], y=subset['drainage_density_km_km2'],
                          mode='markers', name=f'{risk} risk',
                          marker=dict(color=colors.get(risk, '#45B7D1')),
                          opacity=0.6),
                row=1, col=2
            )
        
        # 3. Correlation heatmap
        if len(available_factors) > 1:
            corr_matrix = df_enhanced[available_factors].corr()
            fig.add_trace(
                go.Heatmap(z=corr_matrix.values, 
                          x=corr_matrix.columns, 
                          y=corr_matrix.columns,
                          colorscale='RdYlBu', zmid=0),
                row=2, col=1
            )
        
        # 4. Infrastructure performance by risk
        for risk_level in df_enhanced['flood_risk_level'].unique():
            subset = df_enhanced[df_enhanced['flood_risk_level'] == risk_level]
            fig.add_trace(
                go.Box(y=subset['drainage_density_km_km2'], name=risk_level,
                      marker_color=colors.get(risk_level, '#45B7D1')),
                row=2, col=2
            )
        
        fig.update_layout(height=800, title_text="Comprehensive Urban Flood Risk Analysis")
        fig.show()
    
    # Advanced Statistical Insights
    print("\n📊 ADVANCED STATISTICAL INSIGHTS")
    print("-" * 50)
    
    # City-level risk ranking
    city_stats = df_enhanced.groupby('city').agg({
        'flood_risk_level': lambda x: (x.isin(['high', 'very_high'])).mean() * 100,
        'elevation_m': 'mean',
        'drainage_density_km_km2': 'mean',
        'ponding_frequency_per_year': 'mean'
    }).round(2)
    
    city_stats.columns = ['High_Risk_Percentage', 'Avg_Elevation', 'Avg_Drainage', 'Avg_Ponding']
    city_stats = city_stats.sort_values('High_Risk_Percentage', ascending=False)
    
    print("🏆 TOP 10 HIGHEST RISK CITIES:")
    print("=" * 70)
    print(f"{'City':<25} {'Risk%':<8} {'Elevation':<12} {'Drainage':<12} {'Ponding':<10}")
    print("-" * 70)
    
    for city in city_stats.head(10).index:
        risk_pct = city_stats.loc[city, 'High_Risk_Percentage']
        elevation = city_stats.loc[city, 'Avg_Elevation']
        drainage = city_stats.loc[city, 'Avg_Drainage']
        ponding = city_stats.loc[city, 'Avg_Ponding']
        print(f"{city:<25} {risk_pct:<8.1f} {elevation:<12.2f} {drainage:<12.3f} {ponding:<10.1f}")
    
    print(f"\n🏆 TOP 10 BEST PERFORMING CITIES:")
    print("=" * 70)
    print(f"{'City':<25} {'Risk%':<8} {'Elevation':<12} {'Drainage':<12} {'Ponding':<10}")
    print("-" * 70)
    
    for city in city_stats.tail(10).index:
        risk_pct = city_stats.loc[city, 'High_Risk_Percentage']
        elevation = city_stats.loc[city, 'Avg_Elevation']
        drainage = city_stats.loc[city, 'Avg_Drainage']
        ponding = city_stats.loc[city, 'Avg_Ponding']
        print(f"{city:<25} {risk_pct:<8.1f} {elevation:<12.2f} {drainage:<12.3f} {ponding:<10.1f}")
    
    # Infrastructure Investment Analysis
    print(f"\n💰 INFRASTRUCTURE INVESTMENT ANALYSIS")
    print("-" * 50)
    
    # Identify critical infrastructure gaps
    high_risk_segments = df_enhanced[df_enhanced['flood_risk_level'].isin(['high', 'very_high'])]
    poor_drainage = df_enhanced[df_enhanced['drainage_density_km_km2'] < df_enhanced['drainage_density_km_km2'].quantile(0.25)]
    low_elevation = df_enhanced[df_enhanced['elevation_m'] < df_enhanced['elevation_m'].quantile(0.25)]
    
    # Priority matrix
    priority_segments = df_enhanced[
        (df_enhanced['flood_risk_level'].isin(['high', 'very_high'])) &
        (df_enhanced['drainage_density_km_km2'] < df_enhanced['drainage_density_km_km2'].quantile(0.25))
    ]
    
    print(f"📊 Infrastructure Investment Priorities:")
    print(f"   🔴 High/Very High Risk Segments: {len(high_risk_segments):,} ({len(high_risk_segments)/len(df_enhanced)*100:.1f}%)")
    print(f"   🚰 Poor Drainage Infrastructure: {len(poor_drainage):,} ({len(poor_drainage)/len(df_enhanced)*100:.1f}%)")
    print(f"   🏔️ Low Elevation Vulnerable Areas: {len(low_elevation):,} ({len(low_elevation)/len(df_enhanced)*100:.1f}%)")
    print(f"   🎯 Priority Intervention Areas: {len(priority_segments):,} ({len(priority_segments)/len(df_enhanced)*100:.1f}%)")
    
    # Cost-benefit analysis
    cost_per_segment = 2000000  # $2M per segment upgrade
    total_investment = len(priority_segments) * cost_per_segment
    potential_damage_prevented = len(priority_segments) * 5000000  # $5M potential damage per segment
    roi = potential_damage_prevented / total_investment if total_investment > 0 else 0
    
    print(f"\n💵 Investment Analysis:")
    print(f"   💰 Total Investment Required: ${total_investment:,}")
    print(f"   🛡️ Potential Damage Prevented: ${potential_damage_prevented:,}")
    print(f"   📈 Return on Investment: {roi:.1f}x")
    print(f"   ⏱️ Payback Period: ~{1/roi:.1f} years (estimated)")
    
    # Regional Analysis
    print(f"\n🌏 REGIONAL RISK ANALYSIS")
    print("-" * 50)
    
    # Group cities by region (simplified)
    region_mapping = {
        'Asia': ['Chennai, India', 'Delhi, India', 'Mumbai, India', 'Ahmedabad, India', 'Bengaluru, India', 'Pune, India',
                'Karachi, Pakistan', 'Dhaka, Bangladesh', 'Bangkok, Thailand', 'Hong Kong, China', 'Shanghai, China',
                'Shenzhen, China', 'Seoul, South Korea', 'Singapore, Singapore', 'Kuala Lumpur, Malaysia', 
                'Hanoi, Vietnam', 'Manila, Philippines', 'Jakarta, Indonesia', 'Colombo, Sri Lanka'],
        'Africa': ['Nairobi, Kenya', 'Durban, South Africa'],
        'North America': ['Washington DC, USA', 'New Orleans, USA', 'Miami, USA', 'San Francisco, USA', 
                         'Vancouver, Canada', 'Montreal, Canada'],
        'Europe': ['Amsterdam, Netherlands', 'Rotterdam, Netherlands', 'Paris, France', 'Rome, Italy', 'Athens, Greece'],
        'Oceania': ['Sydney, Australia', 'Brisbane, Australia'],
        'South America': ['Lima, Peru', 'Bogotá, Colombia']
    }
    
    # Create reverse mapping
    city_to_region = {}
    for region, cities in region_mapping.items():
        for city in cities:
            city_to_region[city] = region
    
    df_enhanced['region'] = df_enhanced['city'].map(city_to_region)
    
    regional_analysis = df_enhanced.groupby('region').agg({
        'flood_risk_level': lambda x: (x.isin(['high', 'very_high'])).mean() * 100,
        'elevation_m': 'mean',
        'drainage_density_km_km2': 'mean',
        'city': 'nunique'
    }).round(2)
    
    regional_analysis.columns = ['High_Risk_Pct', 'Avg_Elevation', 'Avg_Drainage', 'Cities_Count']
    regional_analysis = regional_analysis.sort_values('High_Risk_Pct', ascending=False)
    
    print("🌍 Regional Risk Summary:")
    for region in regional_analysis.index:
        if pd.notna(region):
            risk_pct = regional_analysis.loc[region, 'High_Risk_Pct']
            cities_count = regional_analysis.loc[region, 'Cities_Count']
            avg_elevation = regional_analysis.loc[region, 'Avg_Elevation']
            print(f"   {region}: {risk_pct:.1f}% high risk ({cities_count} cities, avg elevation: {avg_elevation:.1f}m)")
    
    print(f"\n🎊 ANALYSIS COMPLETE!")
    print("=" * 60)
    print("📊 Key Findings:")
    print(f"   • {len(df_enhanced):,} urban segments analyzed across {df_enhanced['city'].nunique()} global cities")
    print(f"   • {len(high_risk_segments):,} segments at high/very high flood risk")
    print(f"   • {len(priority_segments):,} priority areas need immediate infrastructure investment")
    print(f"   • ${total_investment/1e9:.1f}B total investment could prevent ${potential_damage_prevented/1e9:.1f}B in flood damage")
    print()
    print("🚀 Next Steps:")
    print("   1. Launch interactive dashboard: streamlit run dashboard/streamlit_app.py")
    print("   2. Explore detailed city analysis in Jupyter notebooks")
    print("   3. Use findings for municipal flood risk planning")

if __name__ == "__main__":
    main()