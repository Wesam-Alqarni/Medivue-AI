"""
Medivue AI — Root entry point for Streamlit Cloud deployment.
Streamlit Cloud requires the main file at the repository root.
"""
import sys
import os

# Add project root to path so all src/ imports work
ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

# Hand off to the actual app
from app.streamlit_app import *  # noqa: F401, F403
