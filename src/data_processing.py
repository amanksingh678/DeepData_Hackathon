# Data Processing and Utility Functions for Urban Flood Risk Analysis

import pandas as pd
import numpy as np
from scipy import stats
from sklearn.preprocessing import StandardScaler, LabelEncoder
import warnings
warnings.filterwarnings('ignore')

class FloodRiskDataProcessor:
    """
    A comprehensive data processing class for urban flood risk analysis.
    Handles data cleaning, feature engineering, and quality assessment.
    """
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.quality_report = {}
    
    def load_and_validate_data(self, file_path=None):
        """
        Load dataset and perform initial validation
        """
        # Try to load the real dataset first
        real_data_paths = [
            'urban_pluvial_flood_risk_cleaned.csv',
            'data/urban_pluvial_flood_risk_cleaned.csv',
            '../urban_pluvial_flood_risk_cleaned.csv'
        ]
        
        if file_path:
            real_data_paths.insert(0, file_path)
        
        for path in real_data_paths:
            try:
                df = pd.read_csv(path)
                print(f"✅ Real dataset loaded successfully: {df.shape}")
                return self.process_real_dataset(df)
            except FileNotFoundError:
                continue
        
        print("❌ Real dataset not found. Creating sample data for demonstration...")
        return self.create_sample_dataset()
    
    def create_sample_dataset(self, n_samples=5000):
        """
        Create a comprehensive sample dataset for demonstration
        """
        np.random.seed(42)
        
        cities = ['Mumbai', 'Jakarta', 'Miami', 'London', 'Tokyo', 'Lagos', 
                 'Bangkok', 'New Orleans', 'Venice', 'Amsterdam', 'Houston', 'Manila']
        
        data = {
            'city': np.random.choice(cities, n_samples),
            'segment_id': range(n_samples),
            'ward_id': np.random.randint(1, 50, n_samples),
            'latitude': np.random.uniform(-60, 60, n_samples),
            'longitude': np.random.uniform(-180, 180, n_samples),
            'elevation_m': np.random.gamma(2, 25, n_samples),  # More realistic elevation distribution
            'drainage_density_km_km2': np.random.exponential(1.5, n_samples),
            'land_use': np.random.choice(['residential', 'commercial', 'industrial', 
                                        'green_space', 'mixed_use'], n_samples, 
                                      p=[0.4, 0.2, 0.15, 0.15, 0.1]),
            'soil_type': np.random.choice(['clay', 'sand', 'loam', 'rock', 'peat'], 
                                        n_samples, p=[0.3, 0.25, 0.25, 0.15, 0.05]),
            'rainfall_intensity_mm_h': np.random.exponential(8, n_samples),
            'annual_rainfall_mm': np.random.normal(1200, 400, n_samples),
            'population_density_per_km2': np.random.lognormal(8, 1.2, n_samples),
            'flood_risk_level': np.random.choice(['low', 'medium', 'high', 'very_high'], 
                                               n_samples, p=[0.3, 0.35, 0.25, 0.1]),
            'ponding_frequency_per_year': np.random.poisson(4, n_samples),
            'temperature_avg_c': np.random.normal(24, 8, n_samples),
            'humidity_avg_percent': np.random.normal(70, 15, n_samples),
            'gdp_per_capita_usd': np.random.lognormal(9, 1, n_samples),
            'infrastructure_age_years': np.random.gamma(3, 8, n_samples)
        }
        
        df = pd.DataFrame(data)
        
        # Add some realistic correlations and data quality issues
        df = self._add_realistic_patterns(df)
        df = self._introduce_data_quality_issues(df)
        
        return df
    
    def _add_realistic_patterns(self, df):
        """
        Add realistic correlations between variables
        """
        # Lower elevation = higher flood risk (with some noise)
        elevation_effect = (100 - df['elevation_m']) / 100
        elevation_effect = np.clip(elevation_effect, 0, 1)
        
        # Adjust flood risk based on elevation
        risk_adjustment = elevation_effect * 0.6 + np.random.normal(0, 0.2, len(df))
        risk_probs = np.array([0.3, 0.35, 0.25, 0.1])  # base probabilities
        
        # Adjust ponding frequency based on drainage and rainfall
        df['ponding_frequency_per_year'] = np.maximum(0, 
            df['ponding_frequency_per_year'] + 
            (df['rainfall_intensity_mm_h'] / 10) - 
            (df['drainage_density_km_km2'] * 2) + 
            np.random.normal(0, 1, len(df))
        ).astype(int)
        
        # Temperature correlation with humidity
        df['humidity_avg_percent'] = np.clip(
            df['humidity_avg_percent'] + (df['temperature_avg_c'] - 24) * 0.5,
            20, 95
        )
        
        return df
    
    def _introduce_data_quality_issues(self, df):
        """
        Introduce realistic data quality issues
        """
        n = len(df)
        
        # Add missing values (2-5% for most columns)
        missing_columns = ['rainfall_intensity_mm_h', 'humidity_avg_percent', 
                          'gdp_per_capita_usd', 'infrastructure_age_years']
        
        for col in missing_columns:
            missing_idx = np.random.choice(n, size=int(n * 0.03), replace=False)
            df.loc[missing_idx, col] = np.nan
        
        # Add outliers in temperature and population
        outlier_idx = np.random.choice(n, size=int(n * 0.02), replace=False)
        df.loc[outlier_idx, 'temperature_avg_c'] = np.random.uniform(-20, 50, len(outlier_idx))
        
        outlier_idx = np.random.choice(n, size=int(n * 0.01), replace=False)
        df.loc[outlier_idx, 'population_density_per_km2'] = np.random.uniform(50000, 100000, len(outlier_idx))
        
        # Add some duplicate rows (1%)
        duplicate_idx = np.random.choice(n, size=int(n * 0.01), replace=False)
        duplicates = df.iloc[duplicate_idx].copy()
        df = pd.concat([df, duplicates], ignore_index=True)
        
        return df
    
    def assess_data_quality(self, df):
        """
        Comprehensive data quality assessment
        """
        report = {}
        
        # Missing values
        missing_data = df.isnull().sum()
        report['missing_values'] = {
            'total_missing': missing_data.sum(),
            'columns_with_missing': missing_data[missing_data > 0].to_dict(),
            'missing_percentage': (missing_data / len(df) * 100).to_dict()
        }
        
        # Duplicates
        report['duplicates'] = {
            'total_duplicates': df.duplicated().sum(),
            'duplicate_percentage': df.duplicated().sum() / len(df) * 100
        }
        
        # Outliers (using IQR method)
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        outliers = {}
        
        for col in numeric_cols:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outlier_count = ((df[col] < lower_bound) | (df[col] > upper_bound)).sum()
            outliers[col] = {
                'count': outlier_count,
                'percentage': outlier_count / len(df) * 100,
                'bounds': [lower_bound, upper_bound]
            }
        
        report['outliers'] = outliers
        
        # Data types and ranges
        report['data_types'] = df.dtypes.to_dict()
        report['data_ranges'] = {}
        
        for col in numeric_cols:
            report['data_ranges'][col] = {
                'min': df[col].min(),
                'max': df[col].max(),
                'mean': df[col].mean(),
                'std': df[col].std()
            }
        
        self.quality_report = report
        return report
    
    def clean_data(self, df, remove_duplicates=True, handle_outliers=True):
        """
        Clean the dataset based on quality assessment
        """
        df_clean = df.copy()
        
        # Remove duplicates
        if remove_duplicates:
            initial_shape = df_clean.shape
            df_clean = df_clean.drop_duplicates()
            print(f"Removed {initial_shape[0] - df_clean.shape[0]} duplicate rows")
        
        # Handle outliers (cap extreme values)
        if handle_outliers:
            numeric_cols = df_clean.select_dtypes(include=[np.number]).columns
            
            for col in ['temperature_avg_c', 'population_density_per_km2']:
                if col in df_clean.columns:
                    Q1 = df_clean[col].quantile(0.01)
                    Q99 = df_clean[col].quantile(0.99)
                    df_clean[col] = np.clip(df_clean[col], Q1, Q99)
        
        # Handle missing values with appropriate strategies
        # Forward fill for some numeric columns
        for col in ['rainfall_intensity_mm_h', 'humidity_avg_percent']:
            if col in df_clean.columns:
                df_clean[col] = df_clean[col].fillna(df_clean[col].median())
        
        # More sophisticated imputation for economic indicators
        if 'gdp_per_capita_usd' in df_clean.columns:
            # Fill with city-specific median
            df_clean['gdp_per_capita_usd'] = df_clean.groupby('city')['gdp_per_capita_usd'].transform(
                lambda x: x.fillna(x.median())
            )
        
        print(f"Data cleaning completed. Final shape: {df_clean.shape}")
        return df_clean
    
    def engineer_features(self, df):
        """
        Create derived features for enhanced analysis
        """
        df_enhanced = df.copy()
        
        # Risk-related ratios and indices
        if all(col in df.columns for col in ['drainage_density_km_km2', 'rainfall_intensity_mm_h']):
            df_enhanced['drainage_to_rainfall_ratio'] = (
                df_enhanced['drainage_density_km_km2'] / 
                (df_enhanced['rainfall_intensity_mm_h'] + 1)  # Add 1 to avoid division by zero
            )
        
        # Elevation categories
        if 'elevation_m' in df.columns:
            df_enhanced['elevation_category'] = pd.cut(
                df_enhanced['elevation_m'], 
                bins=[0, 10, 25, 50, 100, np.inf], 
                labels=['very_low', 'low', 'medium', 'high', 'very_high']
            )
        
        # Population density categories
        if 'population_density_per_km2' in df.columns:
            df_enhanced['density_category'] = pd.cut(
                df_enhanced['population_density_per_km2'],
                bins=[0, 1000, 5000, 15000, np.inf],
                labels=['sparse', 'moderate', 'dense', 'very_dense']
            )
        
        # Rainfall intensity categories
        if 'rainfall_intensity_mm_h' in df.columns:
            df_enhanced['rainfall_category'] = pd.cut(
                df_enhanced['rainfall_intensity_mm_h'],
                bins=[0, 5, 15, 30, np.inf],
                labels=['light', 'moderate', 'heavy', 'extreme']
            )
        
        # Composite risk score (simplified version)
        risk_factors = []
        weights = []
        
        if 'elevation_m' in df.columns:
            # Lower elevation = higher risk
            elevation_risk = 1 / (df_enhanced['elevation_m'] + 1)
            risk_factors.append(elevation_risk)
            weights.append(0.3)
        
        if 'drainage_density_km_km2' in df.columns:
            # Lower drainage density = higher risk
            drainage_risk = 1 / (df_enhanced['drainage_density_km_km2'] + 1)
            risk_factors.append(drainage_risk)
            weights.append(0.25)
        
        if 'rainfall_intensity_mm_h' in df.columns:
            # Higher rainfall = higher risk
            rainfall_risk = df_enhanced['rainfall_intensity_mm_h'] / df_enhanced['rainfall_intensity_mm_h'].max()
            risk_factors.append(rainfall_risk)
            weights.append(0.25)
        
        if 'population_density_per_km2' in df.columns:
            # Higher density = higher risk (infrastructure strain)
            density_risk = df_enhanced['population_density_per_km2'] / df_enhanced['population_density_per_km2'].max()
            risk_factors.append(density_risk)
            weights.append(0.2)
        
        if risk_factors:
            # Normalize weights
            weights = np.array(weights) / sum(weights)
            
            # Calculate composite risk score
            risk_matrix = np.column_stack(risk_factors)
            df_enhanced['composite_risk_score'] = np.average(risk_matrix, axis=1, weights=weights)
            
            # Create risk score categories
            df_enhanced['computed_risk_category'] = pd.cut(
                df_enhanced['composite_risk_score'],
                bins=[0, 0.25, 0.5, 0.75, 1.0],
                labels=['low', 'medium', 'high', 'very_high']
            )
        
        print(f"Feature engineering completed. Added {df_enhanced.shape[1] - df.shape[1]} new features")
        return df_enhanced
    
    def process_real_dataset(self, df):
        """
        Process the real urban flood risk dataset
        """
        print("🔄 Processing real urban flood risk dataset...")
        
        # Rename columns to match our analysis framework
        column_mapping = {
            'city_name': 'city',
            'drainage_density_km_per_km2': 'drainage_density_km_km2',
            'historical_rainfall_intensity_mm_hr': 'rainfall_intensity_mm_h',
            'elevation_m': 'elevation_m',
            'latitude': 'latitude',
            'longitude': 'longitude'
        }
        
        df_processed = df.rename(columns=column_mapping)
        
        # Extract main land use type
        land_use_cols = [col for col in df.columns if col.startswith('land_use_')]
        land_use_mapping = {}
        for idx, row in df.iterrows():
            for col in land_use_cols:
                if row[col]:
                    land_use_type = col.replace('land_use_', '').lower()
                    land_use_mapping[idx] = land_use_type
                    break
            if idx not in land_use_mapping:
                land_use_mapping[idx] = 'mixed'
        
        df_processed['land_use'] = pd.Series(land_use_mapping)
        
        # Extract main soil type
        soil_cols = [col for col in df.columns if col.startswith('soil_group_')]
        soil_mapping = {}
        for idx, row in df.iterrows():
            for col in soil_cols:
                if row[col]:
                    soil_type = col.replace('soil_group_', '').lower()
                    soil_mapping[idx] = soil_type
                    break
            if idx not in soil_mapping:
                soil_mapping[idx] = 'unknown'
        
        df_processed['soil_type'] = pd.Series(soil_mapping)
        
        # Process risk labels into categories
        def categorize_risk(risk_label):
            if pd.isna(risk_label) or risk_label == 'monitor':
                return 'low'
            elif 'ponding_hotspot' in risk_label or 'extreme_rain_history' in risk_label:
                return 'very_high'
            elif 'low_lying' in risk_label or 'sparse_drainage' in risk_label:
                return 'high'
            else:
                return 'medium'
        
        df_processed['flood_risk_level'] = df_processed['risk_labels'].apply(categorize_risk)
        
        # Create synthetic ponding frequency based on risk labels
        def estimate_ponding_frequency(risk_label):
            if pd.isna(risk_label) or risk_label == 'monitor':
                return np.random.poisson(1)
            elif 'ponding_hotspot' in risk_label:
                return np.random.poisson(8)
            elif 'extreme_rain_history' in risk_label:
                return np.random.poisson(6)
            elif 'low_lying' in risk_label:
                return np.random.poisson(4)
            elif 'sparse_drainage' in risk_label:
                return np.random.poisson(5)
            else:
                return np.random.poisson(2)
        
        np.random.seed(42)
        df_processed['ponding_frequency_per_year'] = df_processed['risk_labels'].apply(estimate_ponding_frequency)
        
        # Add population density (synthetic but realistic)
        np.random.seed(42)
        city_pop_base = {
            'Chennai, India': 26000,
            'Delhi, India': 29000,
            'Mumbai, India': 31000,
            'Ahmedabad, India': 12000,
            'Bengaluru, India': 11000,
            'Pune, India': 8000,
            'Karachi, Pakistan': 24000,
            'Dhaka, Bangladesh': 44000,
            'Bangkok, Thailand': 14000,
            'Hong Kong, China': 25000,
            'Shanghai, China': 24000,
            'Shenzhen, China': 17000,
            'Seoul, South Korea': 17000,
            'Singapore, Singapore': 21000,
            'Kuala Lumpur, Malaysia': 8000,
            'Hanoi, Vietnam': 9000,
            'Manila, Philippines': 43000,
            'Jakarta, Indonesia': 38000,
            'Colombo, Sri Lanka': 15000,
            'Nairobi, Kenya': 5000,
            'Durban, South Africa': 3000,
            'Washington DC, USA': 4000,
            'New Orleans, USA': 2000,
            'Miami, USA': 3000,
            'San Francisco, USA': 7000,
            'Vancouver, Canada': 5400,
            'Montreal, Canada': 4000,
            'Amsterdam, Netherlands': 5000,
            'Rotterdam, Netherlands': 3000,
            'Paris, France': 21000,
            'Rome, Italy': 8000,
            'Athens, Greece': 17000,
            'Sydney, Australia': 400,
            'Brisbane, Australia': 150,
            'Lima, Peru': 3000,
            'Bogotá, Colombia': 4300
        }
        
        df_processed['population_density_per_km2'] = df_processed['city'].map(
            lambda x: city_pop_base.get(x, 5000) * np.random.lognormal(0, 0.5)
        )
        
        # Add temperature data (synthetic but realistic)
        city_temp_base = {
            'Chennai, India': 29, 'Delhi, India': 25, 'Mumbai, India': 27,
            'Ahmedabad, India': 27, 'Bengaluru, India': 23, 'Pune, India': 24,
            'Karachi, Pakistan': 26, 'Dhaka, Bangladesh': 26, 'Bangkok, Thailand': 28,
            'Hong Kong, China': 23, 'Shanghai, China': 16, 'Shenzhen, China': 23,
            'Seoul, South Korea': 12, 'Singapore, Singapore': 27, 'Kuala Lumpur, Malaysia': 27,
            'Hanoi, Vietnam': 24, 'Manila, Philippines': 28, 'Jakarta, Indonesia': 27,
            'Colombo, Sri Lanka': 27, 'Nairobi, Kenya': 19, 'Durban, South Africa': 21,
            'Washington DC, USA': 14, 'New Orleans, USA': 20, 'Miami, USA': 25,
            'San Francisco, USA': 14, 'Vancouver, Canada': 10, 'Montreal, Canada': 7,
            'Amsterdam, Netherlands': 10, 'Rotterdam, Netherlands': 10, 'Paris, France': 11,
            'Rome, Italy': 16, 'Athens, Greece': 19, 'Sydney, Australia': 18,
            'Brisbane, Australia': 21, 'Lima, Peru': 19, 'Bogotá, Colombia': 14
        }
        
        df_processed['temperature_avg_c'] = df_processed['city'].map(
            lambda x: city_temp_base.get(x, 20) + np.random.normal(0, 3)
        )
        
        print(f"✅ Real dataset processed: {df_processed.shape}")
        return df_processed
    
    def prepare_for_analysis(self, file_path=None, df=None):
        """
        Complete data preparation pipeline
        """
        if df is None:
            df = self.load_and_validate_data(file_path)
        
        # Assess quality
        quality_report = self.assess_data_quality(df)
        
        # Clean data
        df_clean = self.clean_data(df)
        
        # Engineer features
        df_final = self.engineer_features(df_clean)
        
        return df_final, quality_report

# Utility functions for analysis
def calculate_correlation_matrix(df, method='pearson'):
    """Calculate correlation matrix for numeric variables"""
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    return df[numeric_cols].corr(method=method)

def identify_high_risk_segments(df, risk_column='flood_risk_level', threshold='high'):
    """Identify segments with high flood risk"""
    if threshold == 'high':
        return df[df[risk_column].isin(['high', 'very_high'])]
    else:
        return df[df[risk_column] == threshold]

def compare_cities(df, metric_columns):
    """Compare cities across multiple metrics"""
    city_comparison = df.groupby('city')[metric_columns].agg(['mean', 'std', 'count']).round(3)
    return city_comparison

def calculate_risk_by_category(df, category_column, risk_column='flood_risk_level'):
    """Calculate risk distribution by category"""
    risk_dist = pd.crosstab(df[category_column], df[risk_column], normalize='index') * 100
    return risk_dist.round(2)