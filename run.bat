@echo off
echo Installing dependencies...
pip install -r requirements.txt

echo Starting E-Tongue Herbal Analyzer...
streamlit run app.py --server.port 8501 --server.address localhost

pause