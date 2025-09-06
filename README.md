# 🌿 E-Tongue Herbal Quality Analyzer

An AI-enabled sensor-integrated system for objective quality assessment of Ayurvedic herbal samples using electronic tongue technology.

## Features

### 🔬 Real-time Analysis
- Multi-sensor e-tongue array simulation (6 taste modalities)
- AI-powered herb identification using Random Forest ML model
- Quality scoring and adulteration detection
- Interactive taste profile visualization

### 🗄️ Database Management
- Comprehensive herbal database with taste profiles
- 8 pre-configured Ayurvedic herbs (Ashwagandha, Turmeric, Neem, etc.)
- Visual comparison tools

### ⚙️ System Calibration
- Sensor status monitoring
- Model performance metrics
- Threshold configuration
- Quality check utilities

### 📋 Reporting & Analytics
- Historical analysis reports
- Quality trend monitoring
- Batch tracking
- Statistical summaries

## Technology Stack

- **Frontend**: Streamlit with custom CSS styling
- **ML/AI**: Scikit-learn (Random Forest Classifier)
- **Visualization**: Plotly, Seaborn
- **Data Processing**: Pandas, NumPy

## Installation & Usage

### Quick Start
1. Double-click `run.bat` to install dependencies and start the application
2. Open your browser to `http://localhost:8501`

### Manual Installation
```bash
pip install -r requirements.txt
streamlit run app.py
```

## System Architecture

### Sensor Simulation
- 6 taste sensors: Sweet, Sour, Salty, Bitter, Pungent, Astringent
- Realistic noise simulation for sensor readings
- Threshold detection capabilities

### AI Model
- Random Forest classifier trained on 800+ samples
- StandardScaler for feature normalization
- 90%+ accuracy on herb identification

### Quality Assessment
- Multi-criteria quality scoring
- 4-tier grading system (Premium, Good, Average, Poor)
- Adulteration risk assessment

## Supported Herbs

1. **Ashwagandha** - Sweet, Bitter, Astringent dominant
2. **Turmeric** - Bitter, Pungent dominant
3. **Neem** - Highly bitter, Astringent
4. **Brahmi** - Bitter, Sweet balance
5. **Amla** - Sour, Astringent, Sweet
6. **Ginger** - Highly pungent, Sweet
7. **Tulsi** - Pungent, Bitter balance
8. **Arjuna** - Astringent, Bitter dominant

## Future Enhancements

- Integration with real sensor hardware
- Cloud database connectivity
- Mobile app development
- Advanced ML models (Neural Networks)
- Regulatory compliance modules

## License

This project is developed for research and educational purposes in Ayurvedic herb quality assessment.