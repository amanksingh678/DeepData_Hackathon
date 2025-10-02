# Urban Flood Risk Analysis - Setup and Installation Guide

## Quick Start Guide

### 1. Prerequisites

- Python 3.8 or higher
- Git (for cloning the repository)
- Kaggle account (for dataset download)

### 2. Installation Steps

#### Step 1: Clone/Download the Project

```bash
git clone <your-repository-url>
cd urban_flood_analysis
```

#### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

#### Step 3: Download Dataset (Optional)

- Go to: https://www.kaggle.com/datasets/pratyushpuri/urban-flood-risk-data-global-city-analysis-2025
- Download the dataset
- Place the CSV file in the `data/` directory as `urban_flood_risk_data.csv`

**Note:** If you don't download the dataset, the application will automatically generate sample data for demonstration.

#### Step 4: Run the Analysis

##### Option A: Jupyter Notebook Analysis

```bash
jupyter notebook notebooks/01_data_exploration.ipynb
```

##### Option B: Interactive Dashboard

```bash
streamlit run dashboard/streamlit_app.py
```

## Project Structure Explained

```
urban_flood_analysis/
├── data/                          # Dataset storage
│   └── urban_flood_risk_data.csv  # Main dataset (download from Kaggle)
├── notebooks/                     # Jupyter notebooks for analysis
│   ├── 01_data_exploration.ipynb  # Initial data exploration
│   ├── 02_data_cleaning.ipynb     # Data cleaning and preparation
│   └── 03_eda_analysis.ipynb      # Main EDA analysis
├── src/                           # Python source code
│   ├── data_processing.py         # Data processing utilities
│   └── visualization.py           # Visualization functions
├── dashboard/                     # Interactive dashboard
│   └── streamlit_app.py           # Streamlit dashboard application
├── visualizations/                # Generated plots and charts
├── presentation/                  # Final presentation materials
├── reports/                       # Analysis reports
│   └── research_questions.md      # Detailed research questions
└── requirements.txt               # Python dependencies
```

## Key Features

### 🔍 Comprehensive EDA Analysis

- **Data Quality Assessment**: Missing values, outliers, duplicates analysis
- **Feature Engineering**: Risk scores, categorical variables, derived metrics
- **Statistical Analysis**: Correlations, distributions, significance testing

### 📊 Advanced Visualizations

- **Risk Distribution Analysis**: By city, land use, elevation categories
- **Infrastructure Performance**: Drainage density vs ponding frequency
- **Geographic Mapping**: Risk hotspots visualization (if coordinates available)
- **City Comparisons**: Multi-dimensional performance analysis

### 🎛️ Interactive Dashboard

- **Real-time Filtering**: By city, risk level, and other parameters
- **Policy Simulation**: Impact modeling for infrastructure improvements
- **Dynamic Visualizations**: Plotly-based interactive charts
- **Export Capabilities**: Download insights and visualizations

### 🎯 Research Questions Addressed

1. Elevation vs flood risk correlation across cities
2. Drainage infrastructure effectiveness analysis
3. Land use vulnerability patterns
4. Soil type impact on flood risk
5. Rainfall intensity threshold identification
6. Population density vs infrastructure strain
7. Cross-city risk comparisons
8. Infrastructure equity analysis
9. Multi-factor risk hotspot identification
10. Climate variability impact assessment

## Usage Examples

### Running the Complete Analysis Pipeline

```python
from src.data_processing import FloodRiskDataProcessor
from src.visualization import FloodRiskVisualizer

# Initialize processors
processor = FloodRiskDataProcessor()
visualizer = FloodRiskVisualizer()

# Load and process data
df, quality_report = processor.prepare_for_analysis('data/urban_flood_risk_data.csv')

# Generate visualizations
visualizer.plot_data_quality_overview(quality_report)
visualizer.plot_risk_distribution_analysis(df)
visualizer.plot_elevation_risk_analysis(df)
```

### Creating Custom Analysis

```python
# Custom risk analysis
high_risk_areas = df[df['flood_risk_level'].isin(['high', 'very_high'])]
city_comparison = df.groupby('city')['elevation_m'].mean().sort_values()

# Generate insights
insights = {
    'total_high_risk_segments': len(high_risk_areas),
    'avg_elevation_high_risk': high_risk_areas['elevation_m'].mean(),
    'cities_most_at_risk': city_comparison.head(3).index.tolist()
}
```

## Troubleshooting

### Common Issues

#### 1. Module Import Errors

```bash
# Make sure you're in the project directory
cd urban_flood_analysis

# Install dependencies
pip install -r requirements.txt
```

#### 2. Dataset Not Found

- The application will automatically generate sample data
- To use real data, download from Kaggle and place in `data/` directory

#### 3. Dashboard Not Loading

```bash
# Check if streamlit is installed
pip install streamlit

# Run with full path
python -m streamlit run dashboard/streamlit_app.py
```

#### 4. Visualization Issues

```bash
# Install additional plotting dependencies
pip install plotly matplotlib seaborn
```

## Customization

### Adding New Visualizations

1. Create new functions in `src/visualization.py`
2. Import and use in notebooks or dashboard
3. Follow the existing pattern for consistency

### Extending Analysis

1. Add new research questions to `reports/research_questions.md`
2. Implement analysis in Jupyter notebooks
3. Create corresponding visualizations

### Modifying Dashboard

1. Edit `dashboard/streamlit_app.py`
2. Add new pages/sections as needed
3. Update filters and controls

## Performance Optimization

### For Large Datasets

- Use data sampling for initial exploration
- Implement data chunking for processing
- Cache processed results using `@st.cache_data`

### Memory Management

- Process data in batches
- Use appropriate data types (categories for strings)
- Clear unused variables with `del`

## Contributing

### Code Style

- Follow PEP 8 guidelines
- Use meaningful variable names
- Add docstrings to functions
- Comment complex logic

### Testing

- Test with sample data first
- Validate visualizations manually
- Check dashboard functionality

## Resources

### Documentation

- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [Plotly Documentation](https://plotly.com/python/)
- [Streamlit Documentation](https://docs.streamlit.io/)

### Dataset Information

- Original Dataset: [Kaggle Urban Flood Risk Data](https://www.kaggle.com/datasets/pratyushpuri/urban-flood-risk-data-global-city-analysis-2025)
- Data Dictionary: See notebook analysis for column descriptions

### Related Research

- Urban flood risk assessment methodologies
- Climate change impact on urban drainage
- Infrastructure resilience planning

## License and Usage

This project is designed for educational and research purposes. When using this analysis framework:

1. **Cite the original dataset** from Kaggle
2. **Reference methodologies** used in your work
3. **Validate insights** with domain experts before policy recommendations
4. **Consider local context** when applying insights to specific cities

## Support

For questions or issues:

1. Check the troubleshooting section above
2. Review the documentation in the notebooks
3. Examine the code comments for guidance
4. Test with sample data first

## Next Steps

After completing the basic analysis:

1. **Extend to more cities** with additional data sources
2. **Integrate real-time data** from weather services
3. **Develop predictive models** for early warning systems
4. **Create policy impact assessments** with economic modeling
5. **Build stakeholder presentations** for specific cities
