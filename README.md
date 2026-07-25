---
title: IMD Fog Forecasting
emoji: 🌫️
colorFrom: blue
colorTo: indigo
sdk: streamlit
sdk_version: 1.36.0
app_file: frontend/app.py
pinned: false
---

# 🌫️ Weather Fog Analysis & Forecasting System

<div align="center">
  <img src="report/ui.png" alt="IMD Fog Forecasting Dashboard UI" width="100%">
</div>

##  Overview
The **Weather Fog Analysis & Forecasting System** is a sophisticated, machine learning-powered web application designed to analyze meteorological data and predict fog severity 24 hours in advance. Fog severely impacts aviation, transportation, and daily life, particularly during the winter months in Northern India. This platform provides an interactive, visually rich interface for both meteorologists and general users to explore historical trends, analyze real-time meteorological relationships, and generate accurate fog predictions using ensemble ML techniques. 

Built with **Streamlit** and backed by **Supabase**, this tool serves as a comprehensive suite for end-to-end fog classification and analysis.

---

##  Features

- **Interactive Exploratory Data Analysis (EDA)**: Dive deep into temporal patterns, feature distributions, and thermodynamic relationships with responsive Plotly charts.
- **Advanced Machine Learning Models**: Leverage state-of-the-art models including XGBoost, LightGBM, Random Forest, and a custom Stacked Ensemble for robust prediction.
- **Fog Severity Classification**: Models don't just predict binary fog occurrence; they classify severity into distinct, actionable categories:
  - 0: No Fog
  - 1: Shallow Fog
  - 2: Moderate Fog
  - 3: Dense Fog
  - 4: Very Dense Fog
- **Secure Authentication**: Built-in, production-ready user authentication powered by Supabase Auth, including secure cookie-based session persistence, user profiles, and email verification.
- **Prediction History Tracking**: Authenticated users can automatically save their prediction logs to a cloud database, maintaining a history of their specific inputs and the model's outputs.
- **Responsive UI/UX**: A dark-mode optimized, modern glassmorphic interface that seamlessly adapts to different screen sizes.

---

##  Tech Stack

### Frontend & UI
- **[Streamlit](https://streamlit.io/)**: Core framework for building the reactive web interface.
- **[Plotly](https://plotly.com/python/)**: Interactive charts, heatmaps, and geospatial visualizations.
- **Vanilla CSS**: Custom styling, gradients, hover effects, and CSS grid layouts injected into Streamlit.

### Machine Learning & Data Processing
- **[Scikit-Learn](https://scikit-learn.org/)**: Preprocessing, metrics, and baseline models (Random Forest).
- **[XGBoost](https://xgboost.readthedocs.io/) & [LightGBM](https://lightgbm.readthedocs.io/)**: Gradient boosting frameworks utilized for high-performance classification.
- **[Pandas](https://pandas.pydata.org/) & [NumPy](https://numpy.org/)**: Data manipulation and numerical operations.
- **[Imbalanced-Learn (SMOTE)](https://imbalanced-learn.org/)**: Handling extreme class imbalances in the meteorological dataset.

### Backend & Database
- **[Supabase](https://supabase.com/)**: Open-source Firebase alternative used for robust PostgreSQL database management, Row-Level Security (RLS), and native authentication flows.

---

##  Project Structure

```text
IMD/
├── frontend/                  # Streamlit Web Application
│   ├── app.py                 # Main entry point & router
│   ├── components/            # Reusable modules
│   │   ├── auth.py            # Supabase Auth logic & cookie management
│   │   ├── charts.py          # Plotly visualization functions
│   │   ├── database.py        # Database operations (save/get predictions)
│   │   ├── prediction.py      # ML model loading and inference logic
│   │   └── styles.py          # Custom CSS injection and styled components
│   └── views/                 # Application Pages
│       ├── home.py            # Landing page and model metrics
│       ├── auth_page.py       # Login / Sign up flows
│       ├── 3_Dashboard.py     # Interactive EDA & temporal analysis
│       └── 4_Predict.py       # ML Inference & user inputs
├── models/                    # Saved ML Assets
│   ├── best_xgb_model.pkl
│   ├── lightgbm_model.pkl
│   ├── random_forest_model.pkl
│   ├── stacked_ensemble_model.pkl
│   ├── scaler.pkl             # StandardScaler for feature scaling
│   └── target_encoder.pkl     # LabelEncoder for categorical variables
├── data/                      # Raw and processed datasets (ignored in git)
├── report/                    # Project documentation, LaTeX files, and screenshots
│   ├── IMD_FogAnalysis.pdf
│   └── ui.png
├── requirements.txt           # Python dependencies
├── .env                       # Environment variables (Supabase keys)
├── README.md                    # This document
└── Jupyter Notebook Files
```

---

##  Dataset

The model is trained on rich meteorological data collected from weather stations (primarily mimicking IMD data standards). 
Key features involved in the prediction include:

*   **Dry Bulb Temperature (°C)**: Ambient air temperature.
*   **Dew Point Temperature (°C)**: Temperature to which air must be cooled to become saturated.
*   **Relative Humidity (%)**: Automatically derived for inference; critical for fog formation.
*   **Dew Point Depression (DPD)**: The difference between Dry Bulb and Dew Point temperatures. A low DPD is a strong indicator of fog.
*   **Wind Speed (m/s) & Wind Direction**: Influences the dispersion or settling of fog.
*   **Station Pressure (hPa)**: Atmospheric pressure at the station level.
*   **Visibility (m)**: Used as the target variable during training to derive the `fog_class`.

*Note: The raw datasets are kept locally and are not uploaded to version control to respect data constraints. Contact me for Dataset.*

---

##  Methodology / Workflow

1.  **Data Collection & Cleaning**: Handled missing values, removed outliers (like anomalous wind speeds), and formatted timestamps.
2.  **Feature Engineering**: Extracted temporal features (month, hour) to capture diurnal and seasonal cycles. Calculated the Dew Point Depression (DPD), which serves as the most highly correlated predictor of fog.
3.  **Class Imbalance Handling**: Fog (especially Dense Fog) is a minority event compared to clear days. We utilized **SMOTE (Synthetic Minority Over-sampling Technique)** to balance the dataset and prevent the model from becoming heavily biased towards the "No Fog" majority class.
4.  **Model Training**: We trained baseline models (Logistic Regression, Decision Trees) before moving to advanced ensembles. Random Forest, XGBoost, and LightGBM were hyperparameter-tuned using Cross-Validation.
5.  **Stacking**: A Meta-learner (Stacked Ensemble) was created to combine the predictions of XGBoost and LightGBM, yielding the highest overall generalization.
6.  **Deployment**: The serialized models (`.pkl`) were integrated into a Streamlit interface, wrapping the complex backend into an intuitive, user-friendly UI.

---

##  Model Performance / Results

Our models were evaluated using Accuracy, Precision, Recall, and F1-Score, with a heavy emphasis on **Recall for Severe Fog Classes**, as missing a dense fog warning is costlier than a false alarm.

| Model | Overall Accuracy | Macro F1-Score | Notes |
| :--- | :--- | :--- | :--- |
| **Logistic Regression** | ~92.4% | ~0.89 | Strong baseline, prone to slight overfitting on synthetic SMOTE data. |
| **LSTM** | ~94.1% | ~0.92 | Sequential training, handles non-linear boundaries excellently. |
| **XGBoost** | ~94.5% | ~0.93 | Best standalone model, exceptional at capturing minority class nuances. |
| **Transformers** | **~95.2%** | **~0.94** | Self-Attention capturing contextual information. |



---

##  Installation

To run this project locally on your machine, follow these steps:

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/imd-fog-forecasting.git
cd imd-fog-forecasting
```

### 2. Create a Virtual Environment (Recommended)
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
cd frontend
pip install -r requirements.txt
```

### 4. Setup Environment Variables
Create a file named `.env` in the root of the `frontend/` folder. You will need a Supabase project to handle Authentication and Database storage.
```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_anon_key
```

### 5. Database Setup (Supabase)
Navigate to your Supabase SQL Editor and run the required schema scripts to initialize the user profiles and prediction tables. *(Ensure Row-Level Security (RLS) is enabled if deploying publicly).*

```sql
CREATE TABLE public.profiles (
  id uuid references auth.users on delete cascade not null primary key,
  name text,
  username text unique
);
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
-- Add policies for SELECT, INSERT, UPDATE matching auth.uid()

CREATE TABLE public.predictions (
  id uuid default uuid_generate_v4() primary key,
  user_id uuid references auth.users(id),
  input_features jsonb,
  model_used text,
  prediction integer,
  probability float,
  fog_class text,
  created_at timestamp with time zone default timezone('utc'::text, now())
);
ALTER TABLE public.predictions ENABLE ROW LEVEL SECURITY;
-- Add policies for SELECT, INSERT matching auth.uid()
```

---

##  Usage

Once installed and configured, launch the Streamlit application:

```bash
streamlit run app.py
```

1.  **Navigate to `http://localhost:8501`** in your browser.
2.  **Sign Up / Log In**: Use the authentication button in the top right to create an account.
3.  **Explore the Dashboard**: Head to the Interactive Dashboard to analyze feature relationships.
4.  **Predict**: Navigate to the "Make a Fog Prediction" tab. Enter current meteorological readings, select your desired ML model, and hit Predict. Your results will automatically be saved to your cloud profile.

---

##  Future Improvements

- **Real-Time API Integration**: Connect the backend directly to open meteorological APIs (like OpenWeatherMap or IMD's public feeds) to auto-fill current conditions based on geolocation.
- **Time-Series Deep Learning**: Transition from static classification to sequential forecasting using LSTM or Transformer networks to predict fog dynamically over a 48-hour continuous window.
- **Spatial / Geospatial Analysis**: Expand the dataset to include multiple weather stations, allowing the app to map fog progression geographically across a region.
- **Alerting System**: Integrate Twilio or SendGrid to dispatch automated SMS/Email alerts to subscribed users when a `Dense Fog` probability exceeds a certain threshold.

---
Developed by Vaibhav Singh as Data Science Intern at Indian Meteorological Department.