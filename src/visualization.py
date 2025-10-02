# Advanced Visualization Functions for Urban Flood Risk Analysis

import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# Set default style
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class FloodRiskVisualizer:
    """
    Comprehensive visualization class for urban flood risk analysis
    """
    
    def __init__(self, figsize=(12, 8)):
        self.figsize = figsize
        self.color_palette = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']
        
    def plot_data_quality_overview(self, quality_report):
        """
        Create comprehensive data quality visualization
        """
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('Data Quality Assessment Overview', fontsize=16, fontweight='bold')
        
        # Missing values
        if quality_report['missing_values']['columns_with_missing']:
            missing_df = pd.Series(quality_report['missing_values']['missing_percentage'])
            missing_df = missing_df[missing_df > 0].sort_values(ascending=True)
            
            axes[0, 0].barh(range(len(missing_df)), missing_df.values, color='#FF6B6B', alpha=0.7)
            axes[0, 0].set_yticks(range(len(missing_df)))
            axes[0, 0].set_yticklabels(missing_df.index)
            axes[0, 0].set_xlabel('Missing Percentage (%)')
            axes[0, 0].set_title('Missing Values by Column')
            axes[0, 0].grid(axis='x', alpha=0.3)
        else:
            axes[0, 0].text(0.5, 0.5, 'No Missing Values', ha='center', va='center', 
                           transform=axes[0, 0].transAxes, fontsize=14)
            axes[0, 0].set_title('Missing Values by Column')
        
        # Outliers
        outlier_data = []
        outlier_cols = []
        for col, data in quality_report['outliers'].items():
            if data['count'] > 0:
                outlier_data.append(data['percentage'])
                outlier_cols.append(col)
        
        if outlier_data:
            axes[0, 1].bar(range(len(outlier_data)), outlier_data, color='#4ECDC4', alpha=0.7)
            axes[0, 1].set_xticks(range(len(outlier_cols)))
            axes[0, 1].set_xticklabels(outlier_cols, rotation=45, ha='right')
            axes[0, 1].set_ylabel('Outlier Percentage (%)')
            axes[0, 1].set_title('Outliers by Column')
            axes[0, 1].grid(axis='y', alpha=0.3)
        else:
            axes[0, 1].text(0.5, 0.5, 'No Significant Outliers', ha='center', va='center',
                           transform=axes[0, 1].transAxes, fontsize=14)
            axes[0, 1].set_title('Outliers by Column')
        
        # Data completeness pie chart
        total_cells = sum([len(quality_report['data_ranges']) * 1000])  # Assuming 1000 rows
        missing_cells = quality_report['missing_values']['total_missing']
        complete_cells = total_cells - missing_cells
        
        axes[1, 0].pie([complete_cells, missing_cells], 
                      labels=['Complete', 'Missing'], 
                      colors=['#96CEB4', '#FF6B6B'],
                      autopct='%1.1f%%', startangle=90)
        axes[1, 0].set_title('Overall Data Completeness')
        
        # Duplicate information
        dup_percentage = quality_report['duplicates']['duplicate_percentage']
        unique_percentage = 100 - dup_percentage
        
        axes[1, 1].pie([unique_percentage, dup_percentage],
                      labels=['Unique', 'Duplicates'],
                      colors=['#45B7D1', '#FFEAA7'],
                      autopct='%1.1f%%', startangle=90)
        axes[1, 1].set_title('Data Uniqueness')
        
        plt.tight_layout()
        plt.show()
        
        return fig
    
    def plot_correlation_heatmap(self, df, figsize=(14, 10)):
        """
        Create enhanced correlation heatmap
        """
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        corr_matrix = df[numeric_cols].corr()
        
        # Create mask for upper triangle
        mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
        
        plt.figure(figsize=figsize)
        
        # Create heatmap
        sns.heatmap(corr_matrix, mask=mask, annot=True, cmap='RdYlBu_r', center=0,
                   square=True, linewidths=0.5, cbar_kws={"shrink": 0.8}, fmt='.2f')
        
        plt.title('Correlation Matrix - Urban Flood Risk Factors', fontsize=16, fontweight='bold', pad=20)
        plt.tight_layout()
        plt.show()
        
        return corr_matrix
    
    def plot_risk_distribution_analysis(self, df, risk_column='flood_risk_level'):
        """
        Comprehensive risk distribution analysis
        """
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Flood Risk Distribution Analysis', fontsize=16, fontweight='bold')
        
        # Overall risk distribution
        risk_counts = df[risk_column].value_counts()
        colors = self.color_palette[:len(risk_counts)]
        
        axes[0, 0].pie(risk_counts.values, labels=risk_counts.index, autopct='%1.1f%%',
                      colors=colors, startangle=90)
        axes[0, 0].set_title('Overall Flood Risk Distribution')
        
        # Risk by city
        if 'city' in df.columns:
            risk_by_city = pd.crosstab(df['city'], df[risk_column], normalize='index') * 100
            risk_by_city.plot(kind='bar', stacked=True, ax=axes[0, 1], 
                             color=colors, alpha=0.8)
            axes[0, 1].set_title('Risk Distribution by City')
            axes[0, 1].set_xlabel('City')
            axes[0, 1].set_ylabel('Percentage (%)')
            axes[0, 1].legend(title='Risk Level', bbox_to_anchor=(1.05, 1), loc='upper left')
            axes[0, 1].tick_params(axis='x', rotation=45)
        
        # Risk by land use
        if 'land_use' in df.columns:
            risk_by_landuse = pd.crosstab(df['land_use'], df[risk_column], normalize='index') * 100
            risk_by_landuse.plot(kind='bar', ax=axes[1, 0], 
                                color=colors, alpha=0.8)
            axes[1, 0].set_title('Risk Distribution by Land Use')
            axes[1, 0].set_xlabel('Land Use Type')
            axes[1, 0].set_ylabel('Percentage (%)')
            axes[1, 0].legend(title='Risk Level')
            axes[1, 0].tick_params(axis='x', rotation=45)
        
        # Risk by elevation category (if available)
        if 'elevation_category' in df.columns:
            risk_by_elevation = pd.crosstab(df['elevation_category'], df[risk_column], normalize='index') * 100
            risk_by_elevation.plot(kind='bar', ax=axes[1, 1], 
                                  color=colors, alpha=0.8)
            axes[1, 1].set_title('Risk Distribution by Elevation Category')
            axes[1, 1].set_xlabel('Elevation Category')
            axes[1, 1].set_ylabel('Percentage (%)')
            axes[1, 1].legend(title='Risk Level')
            axes[1, 1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.show()
        
        return fig
    
    def plot_elevation_risk_analysis(self, df):
        """
        Detailed elevation vs flood risk analysis
        """
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Elevation vs Flood Risk Analysis', fontsize=16, fontweight='bold')
        
        # Elevation distribution by risk level
        risk_levels = df['flood_risk_level'].unique()
        for i, risk in enumerate(risk_levels):
            subset = df[df['flood_risk_level'] == risk]
            axes[0, 0].hist(subset['elevation_m'], alpha=0.6, label=risk, 
                           color=self.color_palette[i % len(self.color_palette)], bins=30)
        
        axes[0, 0].set_xlabel('Elevation (m)')
        axes[0, 0].set_ylabel('Frequency')
        axes[0, 0].set_title('Elevation Distribution by Risk Level')
        axes[0, 0].legend()
        axes[0, 0].grid(alpha=0.3)
        
        # Box plot of elevation by risk
        df.boxplot(column='elevation_m', by='flood_risk_level', ax=axes[0, 1])
        axes[0, 1].set_title('Elevation Distribution by Risk Level')
        axes[0, 1].set_xlabel('Flood Risk Level')
        axes[0, 1].set_ylabel('Elevation (m)')
        
        # Scatter plot with trend line
        risk_numeric = pd.Categorical(df['flood_risk_level'], 
                                     categories=['low', 'medium', 'high', 'very_high'],
                                     ordered=True).codes
        
        axes[1, 0].scatter(df['elevation_m'], risk_numeric, alpha=0.6, 
                          color=self.color_palette[0])
        
        # Add trend line
        z = np.polyfit(df['elevation_m'], risk_numeric, 1)
        p = np.poly1d(z)
        axes[1, 0].plot(df['elevation_m'], p(df['elevation_m']), "r--", alpha=0.8)
        
        axes[1, 0].set_xlabel('Elevation (m)')
        axes[1, 0].set_ylabel('Risk Level (0=low, 3=very_high)')
        axes[1, 0].set_title('Elevation vs Risk Correlation')
        axes[1, 0].grid(alpha=0.3)
        
        # City-wise elevation vs risk
        if 'city' in df.columns:
            city_elevation_risk = df.groupby(['city', 'flood_risk_level'])['elevation_m'].mean().unstack()
            city_elevation_risk.plot(kind='bar', ax=axes[1, 1], 
                                    color=self.color_palette[:len(risk_levels)])
            axes[1, 1].set_title('Average Elevation by Risk Level and City')
            axes[1, 1].set_xlabel('City')
            axes[1, 1].set_ylabel('Average Elevation (m)')
            axes[1, 1].legend(title='Risk Level')
            axes[1, 1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.show()
        
        return fig
    
    def plot_drainage_infrastructure_analysis(self, df):
        """
        Comprehensive drainage infrastructure analysis
        """
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Drainage Infrastructure Analysis', fontsize=16, fontweight='bold')
        
        # Drainage density distribution
        axes[0, 0].hist(df['drainage_density_km_km2'], bins=50, alpha=0.7, 
                       color=self.color_palette[1], edgecolor='black')
        axes[0, 0].set_xlabel('Drainage Density (km/km²)')
        axes[0, 0].set_ylabel('Frequency')
        axes[0, 0].set_title('Distribution of Drainage Density')
        axes[0, 0].grid(alpha=0.3)
        
        # Drainage vs Ponding Frequency
        axes[0, 1].scatter(df['drainage_density_km_km2'], df['ponding_frequency_per_year'],
                          alpha=0.6, color=self.color_palette[2])
        
        # Add trend line
        z = np.polyfit(df['drainage_density_km_km2'], df['ponding_frequency_per_year'], 1)
        p = np.poly1d(z)
        axes[0, 1].plot(df['drainage_density_km_km2'], p(df['drainage_density_km_km2']), 
                       "r--", alpha=0.8)
        
        axes[0, 1].set_xlabel('Drainage Density (km/km²)')
        axes[0, 1].set_ylabel('Ponding Frequency (per year)')
        axes[0, 1].set_title('Drainage Density vs Ponding Frequency')
        axes[0, 1].grid(alpha=0.3)
        
        # Drainage efficiency by risk level
        df.boxplot(column='drainage_density_km_km2', by='flood_risk_level', ax=axes[1, 0])
        axes[1, 0].set_title('Drainage Density by Risk Level')
        axes[1, 0].set_xlabel('Flood Risk Level')
        axes[1, 0].set_ylabel('Drainage Density (km/km²)')
        
        # City comparison of drainage infrastructure
        if 'city' in df.columns:
            city_drainage = df.groupby('city')['drainage_density_km_km2'].agg(['mean', 'std'])
            city_drainage['mean'].plot(kind='bar', ax=axes[1, 1], 
                                      color=self.color_palette[3], alpha=0.8,
                                      yerr=city_drainage['std'])
            axes[1, 1].set_title('Average Drainage Density by City')
            axes[1, 1].set_xlabel('City')
            axes[1, 1].set_ylabel('Drainage Density (km/km²)')
            axes[1, 1].tick_params(axis='x', rotation=45)
            axes[1, 1].grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.show()
        
        return fig
    
    def create_interactive_risk_dashboard(self, df):
        """
        Create interactive Plotly dashboard for risk analysis
        """
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Risk Distribution by City', 'Elevation vs Risk', 
                           'Drainage vs Ponding', 'Population Density vs Risk'),
            specs=[[{"type": "bar"}, {"type": "scatter"}],
                   [{"type": "scatter"}, {"type": "box"}]]
        )
        
        # 1. Risk distribution by city
        if 'city' in df.columns:
            risk_city = df.groupby(['city', 'flood_risk_level']).size().unstack(fill_value=0)
            
            for i, risk_level in enumerate(risk_city.columns):
                fig.add_trace(
                    go.Bar(name=risk_level, x=risk_city.index, y=risk_city[risk_level],
                          marker_color=self.color_palette[i % len(self.color_palette)]),
                    row=1, col=1
                )
        
        # 2. Elevation vs Risk scatter
        risk_colors = {'low': '#96CEB4', 'medium': '#FFEAA7', 'high': '#FF6B6B', 'very_high': '#8B0000'}
        
        for risk_level in df['flood_risk_level'].unique():
            subset = df[df['flood_risk_level'] == risk_level]
            fig.add_trace(
                go.Scatter(x=subset['elevation_m'], y=subset['ponding_frequency_per_year'],
                          mode='markers', name=f'{risk_level} risk',
                          marker=dict(color=risk_colors.get(risk_level, '#45B7D1')),
                          opacity=0.6),
                row=1, col=2
            )
        
        # 3. Drainage vs Ponding
        fig.add_trace(
            go.Scatter(x=df['drainage_density_km_km2'], y=df['ponding_frequency_per_year'],
                      mode='markers', name='Drainage vs Ponding',
                      marker=dict(color='#4ECDC4'), opacity=0.6),
            row=2, col=1
        )
        
        # 4. Population density box plot by risk
        for risk_level in df['flood_risk_level'].unique():
            subset = df[df['flood_risk_level'] == risk_level]
            fig.add_trace(
                go.Box(y=subset['population_density_per_km2'], name=risk_level,
                      marker_color=risk_colors.get(risk_level, '#45B7D1')),
                row=2, col=2
            )
        
        # Update layout
        fig.update_layout(
            title_text="Interactive Urban Flood Risk Analysis Dashboard",
            title_x=0.5,
            height=800,
            showlegend=True
        )
        
        # Update axis labels
        fig.update_xaxes(title_text="City", row=1, col=1)
        fig.update_yaxes(title_text="Count", row=1, col=1)
        
        fig.update_xaxes(title_text="Elevation (m)", row=1, col=2)
        fig.update_yaxes(title_text="Ponding Frequency", row=1, col=2)
        
        fig.update_xaxes(title_text="Drainage Density (km/km²)", row=2, col=1)
        fig.update_yaxes(title_text="Ponding Frequency", row=2, col=1)
        
        fig.update_xaxes(title_text="Risk Level", row=2, col=2)
        fig.update_yaxes(title_text="Population Density", row=2, col=2)
        
        return fig
    
    def plot_city_comparison_analysis(self, df):
        """
        Comprehensive city comparison analysis
        """
        if 'city' not in df.columns:
            print("City column not found in dataset")
            return None
        
        # Calculate city-level metrics
        city_metrics = df.groupby('city').agg({
            'elevation_m': 'mean',
            'drainage_density_km_km2': 'mean',
            'rainfall_intensity_mm_h': 'mean',
            'population_density_per_km2': 'mean',
            'ponding_frequency_per_year': 'mean'
        }).round(2)
        
        # Add risk distribution
        high_risk_pct = df[df['flood_risk_level'].isin(['high', 'very_high'])].groupby('city').size() / df.groupby('city').size() * 100
        city_metrics['high_risk_percentage'] = high_risk_pct.fillna(0)
        
        # Create comparison visualization
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        fig.suptitle('Comprehensive City Comparison Analysis', fontsize=16, fontweight='bold')
        
        metrics = ['elevation_m', 'drainage_density_km_km2', 'rainfall_intensity_mm_h', 
                  'population_density_per_km2', 'ponding_frequency_per_year', 'high_risk_percentage']
        titles = ['Average Elevation', 'Drainage Density', 'Rainfall Intensity',
                 'Population Density', 'Ponding Frequency', 'High Risk Areas (%)']
        
        for i, (metric, title) in enumerate(zip(metrics, titles)):
            row, col = i // 3, i % 3
            
            city_metrics[metric].plot(kind='bar', ax=axes[row, col], 
                                     color=self.color_palette[i % len(self.color_palette)],
                                     alpha=0.8)
            axes[row, col].set_title(title)
            axes[row, col].tick_params(axis='x', rotation=45)
            axes[row, col].grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.show()
        
        return city_metrics

# Utility functions for specific visualizations
def create_risk_hotspot_map(df, lat_col='latitude', lon_col='longitude', risk_col='flood_risk_level'):
    """
    Create an interactive map showing risk hotspots
    """
    if not all(col in df.columns for col in [lat_col, lon_col, risk_col]):
        print("Required columns for mapping not found")
        return None
    
    # Create risk score mapping
    risk_scores = {'low': 1, 'medium': 2, 'high': 3, 'very_high': 4}
    df_map = df.copy()
    df_map['risk_score'] = df_map[risk_col].map(risk_scores)
    
    fig = px.scatter_mapbox(df_map, lat=lat_col, lon=lon_col, 
                           color='risk_score', size='ponding_frequency_per_year',
                           hover_data=['city', 'elevation_m', 'drainage_density_km_km2'],
                           color_continuous_scale='Reds',
                           mapbox_style='open-street-map',
                           title='Urban Flood Risk Hotspots')
    
    fig.update_layout(height=600)
    return fig

def plot_policy_impact_simulation(df, scenarios):
    """
    Simulate policy impact scenarios
    """
    fig, axes = plt.subplots(1, len(scenarios), figsize=(6*len(scenarios), 8))
    
    if len(scenarios) == 1:
        axes = [axes]
    
    for i, (scenario_name, scenario_params) in enumerate(scenarios.items()):
        # Apply scenario modifications
        df_scenario = df.copy()
        
        # Example: Improved drainage scenario
        if 'drainage_improvement' in scenario_params:
            df_scenario['drainage_density_km_km2'] *= scenario_params['drainage_improvement']
        
        # Recalculate risk (simplified)
        # This would need more sophisticated modeling in practice
        risk_reduction = scenario_params.get('risk_reduction_factor', 1.0)
        
        # Create comparison
        original_high_risk = (df['flood_risk_level'].isin(['high', 'very_high'])).sum()
        scenario_high_risk = int(original_high_risk * risk_reduction)
        
        categories = ['Low Risk', 'Medium Risk', 'High Risk', 'Very High Risk']
        original_dist = df['flood_risk_level'].value_counts().reindex(
            ['low', 'medium', 'high', 'very_high'], fill_value=0
        )
        
        # Plot comparison
        x = np.arange(len(categories))
        width = 0.35
        
        axes[i].bar(x - width/2, original_dist.values, width, 
                   label='Current', alpha=0.8, color='#FF6B6B')
        
        # Simulate improved distribution
        improved_dist = original_dist.copy()
        improvement = int(original_dist['high'] * (1 - risk_reduction))
        improved_dist['high'] -= improvement
        improved_dist['medium'] += improvement
        
        axes[i].bar(x + width/2, improved_dist.values, width,
                   label=scenario_name, alpha=0.8, color='#4ECDC4')
        
        axes[i].set_xlabel('Risk Level')
        axes[i].set_ylabel('Number of Segments')
        axes[i].set_title(f'Policy Impact: {scenario_name}')
        axes[i].set_xticks(x)
        axes[i].set_xticklabels(categories)
        axes[i].legend()
        axes[i].grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.show()
    
    return fig