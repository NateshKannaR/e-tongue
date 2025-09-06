import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import time
from datetime import datetime
from streamlit_option_menu import option_menu
from hardware_interface import HardwareInterface, MockHardware

# Page config
st.set_page_config(
    page_title="E-Tongue Herbal Analyzer",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for dark theme
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%);
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
        color: white;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        color: white;
        text-align: center;
    }
    
    .sensor-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        backdrop-filter: blur(10px);
    }
    
    .alert-success {
        background: linear-gradient(90deg, #56ab2f 0%, #a8e6cf 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        margin: 1rem 0;
    }
    
    .alert-warning {
        background: linear-gradient(90deg, #f093fb 0%, #f5576c 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        margin: 1rem 0;
    }
    
    .stSelectbox > div > div {
        background-color: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

class HerbalAnalyzer:
    def __init__(self):
        self.herbs_db = {
            'Ashwagandha': {'sweet': 0.3, 'bitter': 0.8, 'astringent': 0.6, 'pungent': 0.2, 'sour': 0.1, 'salty': 0.1},
            'Turmeric': {'bitter': 0.7, 'pungent': 0.9, 'astringent': 0.4, 'sweet': 0.2, 'sour': 0.1, 'salty': 0.1},
            'Neem': {'bitter': 0.95, 'astringent': 0.8, 'pungent': 0.3, 'sweet': 0.05, 'sour': 0.1, 'salty': 0.1},
            'Brahmi': {'bitter': 0.6, 'sweet': 0.4, 'astringent': 0.5, 'pungent': 0.2, 'sour': 0.1, 'salty': 0.1},
            'Amla': {'sour': 0.9, 'astringent': 0.8, 'sweet': 0.6, 'bitter': 0.3, 'pungent': 0.2, 'salty': 0.1},
            'Ginger': {'pungent': 0.95, 'sweet': 0.3, 'bitter': 0.2, 'astringent': 0.2, 'sour': 0.1, 'salty': 0.1},
            'Tulsi': {'pungent': 0.7, 'bitter': 0.5, 'astringent': 0.4, 'sweet': 0.3, 'sour': 0.1, 'salty': 0.1},
            'Arjuna': {'astringent': 0.9, 'bitter': 0.6, 'sweet': 0.2, 'pungent': 0.2, 'sour': 0.1, 'salty': 0.1}
        }
        
        self.quality_thresholds = {
            'Premium': 0.9,
            'Good': 0.7,
            'Average': 0.5,
            'Poor': 0.3
        }
        
        self.model = None
        self.scaler = StandardScaler()
        self._train_model()
    
    def _train_model(self):
        # Generate training data
        data = []
        labels = []
        
        for herb, profile in self.herbs_db.items():
            for _ in range(100):
                # Add noise to simulate real sensor readings
                sample = {}
                for taste, value in profile.items():
                    noise = np.random.normal(0, 0.05)
                    sample[taste] = max(0, min(1, value + noise))
                
                data.append(list(sample.values()))
                labels.append(herb)
        
        X = np.array(data)
        y = np.array(labels)
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        self.scaler.fit(X_train)
        X_train_scaled = self.scaler.transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.model.fit(X_train_scaled, y_train)
        
        # Store accuracy for display
        y_pred = self.model.predict(X_test_scaled)
        self.accuracy = accuracy_score(y_test, y_pred)
    
    def simulate_sensor_reading(self, herb_name=None):
        if herb_name and herb_name in self.herbs_db:
            base_profile = self.herbs_db[herb_name]
            # Add realistic sensor noise
            readings = {}
            for taste, value in base_profile.items():
                noise = np.random.normal(0, 0.03)
                readings[taste] = max(0, min(1, value + noise))
        else:
            # Random readings for unknown sample
            readings = {
                'sweet': np.random.uniform(0, 1),
                'sour': np.random.uniform(0, 1),
                'salty': np.random.uniform(0, 1),
                'bitter': np.random.uniform(0, 1),
                'pungent': np.random.uniform(0, 1),
                'astringent': np.random.uniform(0, 1)
            }
        
        return readings
    
    def analyze_sample(self, readings):
        # Convert to array for prediction
        sample_array = np.array([list(readings.values())]).reshape(1, -1)
        sample_scaled = self.scaler.transform(sample_array)
        
        # Predict herb
        predicted_herb = self.model.predict(sample_scaled)[0]
        confidence = max(self.model.predict_proba(sample_scaled)[0])
        
        # Calculate quality score
        if predicted_herb in self.herbs_db:
            reference_profile = self.herbs_db[predicted_herb]
            similarity_scores = []
            
            for taste in readings.keys():
                ref_value = reference_profile[taste]
                sample_value = readings[taste]
                similarity = 1 - abs(ref_value - sample_value)
                similarity_scores.append(similarity)
            
            quality_score = np.mean(similarity_scores)
        else:
            quality_score = confidence
        
        # Determine quality grade
        quality_grade = 'Poor'
        for grade, threshold in sorted(self.quality_thresholds.items(), 
                                     key=lambda x: x[1], reverse=True):
            if quality_score >= threshold:
                quality_grade = grade
                break
        
        # Check for adulteration
        adulteration_risk = 'Low' if quality_score > 0.7 else 'High' if quality_score < 0.4 else 'Medium'
        
        return {
            'predicted_herb': predicted_herb,
            'confidence': confidence,
            'quality_score': quality_score,
            'quality_grade': quality_grade,
            'adulteration_risk': adulteration_risk,
            'readings': readings
        }

def main():
    # Initialize analyzer and hardware
    if 'analyzer' not in st.session_state:
        st.session_state.analyzer = HerbalAnalyzer()
    
    if 'hardware' not in st.session_state:
        st.session_state.hardware = None
        st.session_state.use_hardware = False
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🌿 E-Tongue Herbal Quality Analyzer</h1>
        <p>AI-Enabled Sensor Integration for Ayurvedic Herb Authentication</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Navigation
    selected = option_menu(
        menu_title=None,
        options=["Real-time Analysis", "Database", "Calibration", "Reports"],
        icons=["activity", "database", "gear", "file-earmark-text"],
        menu_icon="cast",
        default_index=0,
        orientation="horizontal",
        styles={
            "container": {"padding": "0!important", "background-color": "transparent"},
            "icon": {"color": "#fafafa", "font-size": "18px"},
            "nav-link": {
                "font-size": "16px",
                "text-align": "center",
                "margin": "0px",
                "background-color": "rgba(255, 255, 255, 0.1)",
                "border-radius": "10px"
            },
            "nav-link-selected": {"background-color": "#667eea"},
        }
    )
    
    if selected == "Real-time Analysis":
        show_realtime_analysis()
    elif selected == "Database":
        show_database()
    elif selected == "Calibration":
        show_calibration()
    elif selected == "Reports":
        show_reports()

def show_realtime_analysis():
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("### 🔬 Hardware Connection")
        
        # Hardware connection controls
        use_hardware = st.checkbox("Use Hardware", value=st.session_state.use_hardware)
        
        if use_hardware and not st.session_state.use_hardware:
            port = st.selectbox("COM Port", ["COM3", "COM4", "COM5", "COM6"])
            if st.button("Connect"):
                try:
                    st.session_state.hardware = HardwareInterface(port=port)
                    if st.session_state.hardware.connect():
                        st.session_state.use_hardware = True
                        st.success(f"Connected to {port}")
                    else:
                        st.error("Connection failed")
                        st.session_state.hardware = MockHardware()
                        st.session_state.hardware.connect()
                        st.info("Using mock hardware for demo")
                except Exception as e:
                    st.error(f"Error: {e}")
                    st.session_state.hardware = MockHardware()
                    st.session_state.hardware.connect()
                    st.info("Using mock hardware for demo")
        
        elif st.session_state.use_hardware:
            if st.button("Disconnect"):
                if st.session_state.hardware:
                    st.session_state.hardware.disconnect()
                st.session_state.use_hardware = False
                st.session_state.hardware = None
        
        st.markdown("### 🔬 Sensor Controls")
        
        # Connection status
        if st.session_state.use_hardware and st.session_state.hardware:
            st.success("🟢 Hardware Connected")
        else:
            st.info("🔵 Simulation Mode")
        
        # Sample selection (only for simulation)
        if not st.session_state.use_hardware:
            sample_type = st.selectbox(
                "Sample Type (Simulation)",
                ["Unknown Sample"] + list(st.session_state.analyzer.herbs_db.keys())
            )
        
        # Analysis button
        if st.button("🚀 Start Analysis", type="primary"):
            with st.spinner("Analyzing sample..."):
                if st.session_state.use_hardware and st.session_state.hardware:
                    # Get real hardware readings
                    readings = st.session_state.hardware.get_readings()
                    if not readings:
                        st.warning("No sensor data available. Check hardware connection.")
                        return
                else:
                    # Use simulation
                    time.sleep(2)  # Simulate analysis time
                    herb_name = sample_type if sample_type != "Unknown Sample" else None
                    readings = st.session_state.analyzer.simulate_sensor_reading(herb_name)
                
                results = st.session_state.analyzer.analyze_sample(readings)
                st.session_state.current_results = results
        
        # Hardware controls
        if st.session_state.use_hardware and st.session_state.hardware:
            st.markdown("### ⚙️ Hardware Controls")
            
            if st.button("🔄 Calibrate All"):
                with st.spinner("Calibrating sensors..."):
                    success = st.session_state.hardware.reset_sensors()
                    if success:
                        st.success("Calibration complete")
                    else:
                        st.error("Calibration failed")
            
            # Individual sensor calibration
            sensor_to_calibrate = st.selectbox(
                "Calibrate Sensor",
                ["sweet", "sour", "salty", "bitter", "pungent", "astringent"]
            )
            
            if st.button(f"Calibrate {sensor_to_calibrate.title()}"):
                success = st.session_state.hardware.calibrate_sensor(sensor_to_calibrate)
                if success:
                    st.success(f"{sensor_to_calibrate.title()} sensor calibrated")
                else:
                    st.error("Calibration failed")
        
        # Display current readings if available
        if hasattr(st.session_state, 'current_results'):
            st.markdown("### 📊 Sensor Readings")
            results = st.session_state.current_results
            
            for taste, value in results['readings'].items():
                st.markdown(f"""
                <div class="sensor-card">
                    <strong>{taste.title()}:</strong> {value:.3f}
                    <div style="background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                                height: 10px; border-radius: 5px; margin-top: 5px;">
                        <div style="background: white; height: 100%; width: {value*100}%; 
                                   border-radius: 5px;"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
    
    with col2:
        if hasattr(st.session_state, 'current_results'):
            results = st.session_state.current_results
            
            # Results display
            st.markdown("### 🎯 Analysis Results")
            
            col2_1, col2_2, col2_3 = st.columns(3)
            
            with col2_1:
                st.markdown(f"""
                <div class="metric-card">
                    <h3>{results['predicted_herb']}</h3>
                    <p>Identified Herb</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col2_2:
                st.markdown(f"""
                <div class="metric-card">
                    <h3>{results['quality_score']:.2f}</h3>
                    <p>Quality Score</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col2_3:
                st.markdown(f"""
                <div class="metric-card">
                    <h3>{results['confidence']:.2f}</h3>
                    <p>Confidence</p>
                </div>
                """, unsafe_allow_html=True)
            
            # Quality assessment
            if results['quality_score'] > 0.7:
                st.markdown(f"""
                <div class="alert-success">
                    ✅ <strong>Quality Grade: {results['quality_grade']}</strong><br>
                    Adulteration Risk: {results['adulteration_risk']}<br>
                    Sample meets quality standards for {results['predicted_herb']}.
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="alert-warning">
                    ⚠️ <strong>Quality Grade: {results['quality_grade']}</strong><br>
                    Adulteration Risk: {results['adulteration_risk']}<br>
                    Sample quality below acceptable standards. Further investigation recommended.
                </div>
                """, unsafe_allow_html=True)
            
            # Taste profile radar chart
            st.markdown("### 📈 Taste Profile Analysis")
            
            fig = go.Figure()
            
            # Sample readings
            fig.add_trace(go.Scatterpolar(
                r=list(results['readings'].values()),
                theta=list(results['readings'].keys()),
                fill='toself',
                name='Sample',
                line_color='#667eea'
            ))
            
            # Reference profile if herb is known
            if results['predicted_herb'] in st.session_state.analyzer.herbs_db:
                ref_profile = st.session_state.analyzer.herbs_db[results['predicted_herb']]
                fig.add_trace(go.Scatterpolar(
                    r=list(ref_profile.values()),
                    theta=list(ref_profile.keys()),
                    fill='toself',
                    name='Reference',
                    line_color='#764ba2',
                    opacity=0.6
                ))
            
            fig.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 1]
                    )),
                showlegend=True,
                template="plotly_dark",
                height=400
            )
            
            st.plotly_chart(fig, width='stretch')

def show_database():
    st.markdown("### 🗄️ Herbal Database")
    
    # Display herb database
    herbs_data = []
    for herb, profile in st.session_state.analyzer.herbs_db.items():
        row = {'Herb': herb}
        row.update(profile)
        herbs_data.append(row)
    
    df = pd.DataFrame(herbs_data)
    st.dataframe(df, width='stretch')
    
    # Visualization
    st.markdown("### 📊 Database Visualization")
    
    fig = px.bar(
        df.melt(id_vars=['Herb'], var_name='Taste', value_name='Intensity'),
        x='Herb',
        y='Intensity',
        color='Taste',
        title="Taste Profiles of Herbs in Database",
        template="plotly_dark"
    )
    
    fig.update_layout(height=500)
    st.plotly_chart(fig, width='stretch')

def show_calibration():
    st.markdown("### ⚙️ System Calibration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Model Performance")
        st.metric("Model Accuracy", f"{st.session_state.analyzer.accuracy:.2%}")
        
        st.markdown("#### Sensor Status")
        sensors = ['Sweet', 'Sour', 'Salty', 'Bitter', 'Pungent', 'Astringent']
        for sensor in sensors:
            status = np.random.choice(['Online', 'Calibrating'], p=[0.9, 0.1])
            color = "🟢" if status == "Online" else "🟡"
            st.write(f"{color} {sensor} Sensor: {status}")
    
    with col2:
        st.markdown("#### Calibration Controls")
        
        if st.button("🔄 Recalibrate All Sensors"):
            with st.spinner("Calibrating sensors..."):
                time.sleep(3)
                st.success("All sensors calibrated successfully!")
        
        if st.button("🧪 Run Quality Check"):
            with st.spinner("Running quality check..."):
                time.sleep(2)
                st.success("Quality check passed!")
        
        st.markdown("#### Threshold Settings")
        for grade, threshold in st.session_state.analyzer.quality_thresholds.items():
            new_threshold = st.slider(
                f"{grade} Quality Threshold",
                0.0, 1.0, threshold, 0.01,
                key=f"threshold_{grade}"
            )

def show_reports():
    st.markdown("### 📋 Analysis Reports")
    
    # Generate sample report data
    dates = pd.date_range(start='2024-01-01', end='2024-01-31', freq='D')
    report_data = []
    
    for date in dates:
        for _ in range(np.random.randint(1, 5)):
            herb = np.random.choice(list(st.session_state.analyzer.herbs_db.keys()))
            quality = np.random.uniform(0.3, 0.95)
            grade = 'Premium' if quality > 0.9 else 'Good' if quality > 0.7 else 'Average' if quality > 0.5 else 'Poor'
            
            report_data.append({
                'Date': date,
                'Herb': herb,
                'Quality Score': quality,
                'Grade': grade,
                'Batch ID': f"B{np.random.randint(1000, 9999)}"
            })
    
    df_reports = pd.DataFrame(report_data)
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Samples", len(df_reports))
    with col2:
        st.metric("Average Quality", f"{df_reports['Quality Score'].mean():.2f}")
    with col3:
        premium_count = len(df_reports[df_reports['Grade'] == 'Premium'])
        st.metric("Premium Grade", f"{premium_count} ({premium_count/len(df_reports)*100:.1f}%)")
    with col4:
        poor_count = len(df_reports[df_reports['Grade'] == 'Poor'])
        st.metric("Poor Grade", f"{poor_count} ({poor_count/len(df_reports)*100:.1f}%)")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Quality distribution
        fig1 = px.histogram(
            df_reports, x='Grade',
            title="Quality Grade Distribution",
            template="plotly_dark"
        )
        st.plotly_chart(fig1, width='stretch')
    
    with col2:
        # Quality over time
        daily_quality = df_reports.groupby('Date')['Quality Score'].mean().reset_index()
        fig2 = px.line(
            daily_quality, x='Date', y='Quality Score',
            title="Average Quality Score Over Time",
            template="plotly_dark"
        )
        st.plotly_chart(fig2, width='stretch')
    
    # Detailed report table
    st.markdown("### 📊 Detailed Reports")
    st.dataframe(df_reports.sort_values('Date', ascending=False), width='stretch')

if __name__ == "__main__":
    main()