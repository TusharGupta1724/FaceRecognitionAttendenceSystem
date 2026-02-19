@echo off
call conda activate biometric_env
start cmd /k python recognize_face.py
timeout /t 3
start cmd /k streamlit run dashboard/app.py
