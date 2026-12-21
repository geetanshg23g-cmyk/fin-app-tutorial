"""HRSSGY QuantLab — academic credit-risk classification laboratory."""
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, confusion_matrix, f1_score, precision_score,
    recall_score, roc_auc_score, roc_curve, average_precision_score,
    brier_score_loss,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

SOURCE = "https://archive.ics.uci.edu/static/public/144/statlog%2Bgerman%2Bcredit%2Bdata.zip"
SOURCE_PAGE = "https://archive.ics.uci.edu/dataset/144/statloggermancreditdata"
COLS = [
    "Checking account", "Duration (months)", "Credit history", "Purpose",
    "Credit amount", "Savings", "Employment duration", "Installment rate",
    "Personal status and sex", "Other debtors", "Residence duration",
    "Property", "Age", "Other installment plans", "Housing",
    "Existing credits", "Job", "Dependents", "Telephone", "Foreign worker",
    "Credit class",
]
# Exclude explicit demographic variables from this teaching model.
DROP = ["Personal status and sex", "Age", "Foreign worker"]
NUM = ["Duration (months)", "Credit amount", "Installment rate",
       "Residence duration", "Existing credits", "Dependents"]
SEED = 42
