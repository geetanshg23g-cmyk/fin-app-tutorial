import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    roc_curve,
    average_precision_score,
    brier_score_loss
)


# ============================================================
# DATA SOURCE AND CONFIGURATION
# ============================================================

DATA_URL = (
    "https://archive.ics.uci.edu/static/public/144/"
    "statlog%2Bgerman%2Bcredit%2Bdata.zip"
)

SOURCE_PAGE = (
    "https://archive.ics.uci.edu/dataset/144/"
    "statloggermancreditdata"
)

COLUMNS = [

    "Checking Account",
    "Duration",
    "Credit History",
    "Purpose",
    "Credit Amount",
    "Savings",
    "Employment Duration",
    "Installment Rate",
    "Personal Status and Sex",
    "Other Debtors",
    "Residence Duration",
    "Property",
    "Age",
    "Other Installment Plans",
    "Housing",
    "Existing Credits",
    "Job",
    "Dependents",
    "Telephone",
    "Foreign Worker",
    "Credit Class"

]

NUMERICAL_COLUMNS = [

    "Duration",
    "Credit Amount",
    "Installment Rate",
    "Residence Duration",
    "Existing Credits",
    "Dependents"

]

EXCLUDED_COLUMNS = [

    "Personal Status and Sex",
    "Age",
    "Foreign Worker"

]

RANDOM_STATE = 42


# ============================================================
# LOAD PUBLIC GERMAN CREDIT DATASET
# ============================================================

@st.cache_data(ttl=3600, show_spinner=False)
def load_data():

    local_file = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "german.data"
    )

    if local_file.exists():

        df = pd.read_csv(

            local_file,

            sep=r"\s+",

            header=None

        )

    else:

        with urlopen(DATA_URL, timeout=20) as response:

            zip_data = response.read()

        with ZipFile(BytesIO(zip_data)) as archive:

            matching_files = [

                name

                for name in archive.namelist()

                if Path(name).name == "german.data"

            ]

            if not matching_files:

                raise ValueError(
                    "German Credit data file not found."
                )

            raw_data = archive.read(matching_files[0])

        df = pd.read_csv(

            BytesIO(raw_data),

            sep=r"\s+",

            header=None

        )


    if df.shape != (1000, 21):

        raise ValueError(
            "Unexpected German Credit dataset format."
        )


    if df.isna().any().any():

        raise ValueError(
            "Unexpected missing values in the dataset."
        )


    df.columns = COLUMNS


    if set(df["Credit Class"]) != {1, 2}:

        raise ValueError("Invalid credit class labels.")


    # Original UCI labels:
    # 1 = Good Credit
    # 2 = Bad Credit
    #
    # Revised labels:
    # 0 = Good Credit
    # 1 = Bad Credit

    df["Bad Credit"] = (

        df["Credit Class"] == 2

    ).astype(int)


    df = df.drop(columns=["Credit Class"])


    return df


# ============================================================
# STATIC CHART STYLING
# ============================================================

def display_chart(fig, height=450):

    fig.update_layout(

        template="plotly_white",

        paper_bgcolor="#ffffff",

        plot_bgcolor="#f8fafc",

        font=dict(

            color="#172033",

            size=13

        ),

        height=height

    )

    st.plotly_chart(

        fig,

        use_container_width=True,

        theme=None,

        config={

            "staticPlot": True,

            "displayModeBar": False

        }

    )


# ============================================================
# PERFORMANCE METRICS
# ============================================================

def calculate_metrics(y_actual, probabilities, threshold):

    predictions = (

        probabilities >= threshold

    ).astype(int)


    tn, fp, fn, tp = confusion_matrix(

        y_actual,

        predictions,

        labels=[0, 1]

    ).ravel()


    sensitivity = (

        tp / (tp + fn)

        if tp + fn > 0

        else 0

    )


    specificity = (

        tn / (tn + fp)

        if tn + fp > 0

        else 0

    )


    precision = precision_score(

        y_actual,

        predictions,

        zero_division=0

    )


    youden_index = (

        sensitivity + specificity - 1

    )


    # Relative misclassification costs specified
    # in the original UCI dataset documentation.

    misclassification_cost = (

        5 * fn + fp

    )


    return {

        "Threshold": threshold,

        "Accuracy": accuracy_score(
            y_actual,
            predictions
        ),

        "Sensitivity": sensitivity,

        "Specificity": specificity,

        "Precision": precision,

        "F1 Score": f1_score(
            y_actual,
            predictions,
            zero_division=0
        ),

        "ROC-AUC": roc_auc_score(
            y_actual,
            probabilities
        ),

        "Average Precision": average_precision_score(
            y_actual,
            probabilities
        ),

        "Brier Score": brier_score_loss(
            y_actual,
            probabilities
        ),

        "Youden Index": youden_index,

        "Misclassification Cost": misclassification_cost,

        "TP": int(tp),

        "TN": int(tn),

        "FP": int(fp),

        "FN": int(fn)

    }


# ============================================================
# YOUDEN INDEX OPTIMAL THRESHOLD
# ============================================================

def calculate_optimal_threshold(
    y_actual,
    probabilities
):

    fpr, tpr, thresholds = roc_curve(

        y_actual,

        probabilities

    )


    valid = (

        np.isfinite(thresholds)

        & (thresholds >= 0)

        & (thresholds <= 1)

    )


    valid_indices = np.flatnonzero(valid)


    youden_scores = tpr - fpr


    optimal_index = valid_indices[

        np.argmax(
            youden_scores[valid_indices]
        )

    ]


    return float(thresholds[optimal_index])


# ============================================================
# GAIN AND LIFT CALCULATIONS
# ============================================================

def calculate_gain_lift(
    y_actual,
    probabilities
):

    gain_data = pd.DataFrame({

        "Actual": np.asarray(y_actual),

        "Probability": probabilities

    })


    # Group equal probability scores together.

    gain_data = (

        gain_data.groupby("Probability")["Actual"]

        .agg(["count", "sum"])

        .sort_index(ascending=False)

    )


    gain_data["Population Percentage"] = (

        gain_data["count"].cumsum()

        / len(y_actual)

    ) * 100


    gain_data["Cumulative Gain"] = (

        gain_data["sum"].cumsum()

        / np.sum(y_actual)

    ) * 100


    gain_data["Cumulative Lift"] = (

        gain_data["Cumulative Gain"]

        / gain_data["Population Percentage"]

    )


    return gain_data.reset_index()


# ============================================================
# MAIN STREAMLIT MODULE
# ============================================================

def render():

    st.title("Credit Risk & Loan Default Prediction")

    st.caption(
        "HRSSGY QuantLab | Machine Learning Laboratory"
    )

    st.write(

        "Compare Logistic Regression, Decision Tree and "

        "Random Forest models for historical credit risk "

        "classification."

    )


    st.info(

        "This module uses the public German Credit dataset "

        "for academic research. It does not represent actual "

        "customer records of the selected Indian banks, "

        "and its bad-credit scores are not calibrated "

        "probabilities of default or actual lending decisions."

    )


    # ========================================================
    # LOAD DATA
    # ========================================================

    try:

        with st.spinner("Loading German Credit dataset..."):

            df = load_data()

    except Exception as e:

        st.error(

            f"Unable to retrieve the dataset: {e}"

        )

        st.info(

            "If automatic retrieval fails, download "

            "german.data from the official UCI dataset "

            "and place it inside data/german.data."

        )

        st.markdown(

            f"[Download German Credit Dataset]({SOURCE_PAGE})"

        )

        return


    st.markdown(

        f"**Data Source:** "

        f"[UCI Machine Learning Repository]({SOURCE_PAGE})"

    )


    st.caption(

        "Hans Hofmann (1994), Statlog German Credit Data. "

        "DOI: 10.24432/C5NC77 | CC BY 4.0."

    )


    # ========================================================
    # DATASET OVERVIEW
    # ========================================================

    st.subheader("Dataset Overview")


    total_records = len(df)


    good_credit = len(

        df[df["Bad Credit"] == 0]

    )


    bad_credit = len(

        df[df["Bad Credit"] == 1]

    )


    col1, col2, col3, col4 = st.columns(4)


    with col1:

        st.metric(

            "Total Records",

            f"{total_records:,}"

        )


    with col2:

        st.metric(

            "Good Credit",

            good_credit

        )


    with col3:

        st.metric(

            "Bad Credit",

            bad_credit

        )


    with col4:

        st.metric(

            "Bad Credit Rate",

            f"{bad_credit / total_records * 100:.2f}%"

        )


    credit_distribution = pd.DataFrame({

        "Credit Category": [

            "Good Credit",

            "Bad Credit"

        ],

        "Number of Records": [

            good_credit,

            bad_credit

        ]

    })


    fig_distribution = px.pie(

        credit_distribution,

        names="Credit Category",

        values="Number of Records",

        hole=0.55,

        color="Credit Category",

        color_discrete_map={

            "Good Credit": "#0d9488",

            "Bad Credit": "#dc2626"

        },

        title="Credit Risk Classification Distribution"

    )


    display_chart(

        fig_distribution,

        height=400

    )


    # ========================================================
    # EXPLORATORY DATA ANALYSIS
    # ========================================================

    with st.expander("Explore Historical Dataset"):

        st.dataframe(

            df.drop(columns=EXCLUDED_COLUMNS).head(20),

            use_container_width=True

        )

        st.subheader("Numerical Variables")

        st.dataframe(

            df[NUMERICAL_COLUMNS].describe(),

            use_container_width=True

        )


    # ========================================================
    # MODEL CONFIGURATION
    # ========================================================

    st.subheader("Machine Learning Configuration")


    col1, col2, col3 = st.columns(3)


    with col1:

        test_size = st.slider(

            "Testing Data (%)",

            min_value=15,

            max_value=35,

            value=20,

            step=5

        ) / 100


    with col2:

        max_depth = st.slider(

            "Decision Tree / RF Depth",

            min_value=2,

            max_value=15,

            value=5

        )


    with col3:

        n_estimators = st.selectbox(

            "Random Forest Trees",

            [100, 300, 500, 1000],

            index=2

        )


    balancing_method = st.selectbox(

        "Class Imbalance Treatment",

        [

            "Class Weighting",

            "SMOTE-NC",

            "No Resampling"

        ]

    )


    threshold_method = st.radio(

        "Classification Threshold Method",

        [

            "Optimal Youden Index",

            "Manual Threshold"

        ],

        horizontal=True

    )


    manual_threshold = 0.50


    if threshold_method == "Manual Threshold":

        manual_threshold = st.slider(

            "Bad Credit Probability Score Threshold",

            min_value=0.05,

            max_value=0.95,

            value=0.50,

            step=0.05

        )

        st.caption(

            "Manual threshold is for exploring sensitivity. "

            "It should not be tuned using final test results."

        )


    # ========================================================
    # FEATURE SELECTION
    # ========================================================

    X = df.drop(

        columns=[

            "Bad Credit"

        ] + EXCLUDED_COLUMNS

    )


    y = df["Bad Credit"]


    categorical_columns = [

        column

        for column in X.columns

        if column not in NUMERICAL_COLUMNS

    ]


    st.caption(

        "Age, personal status/sex and foreign-worker "

        "attributes are excluded. This does not establish "

        "the fairness of the resulting models."

    )


    # ========================================================
    # TRAIN VALIDATION AND TEST SPLIT
    # ========================================================

    try:

        X_dev, X_test, y_dev, y_test = train_test_split(

            X,

            y,

            test_size=test_size,

            random_state=RANDOM_STATE,

            stratify=y

        )


        X_train, X_val, y_train, y_val = train_test_split(

            X_dev,

            y_dev,

            test_size=0.25,

            random_state=RANDOM_STATE,

            stratify=y_dev

        )


        original_train_size = len(X_train)


        st.subheader("Training and Validation Samples")


        c1, c2, c3 = st.columns(3)


        c1.metric(

            "Training Records",

            len(X_train)

        )


        c2.metric(

            "Validation Records",

            len(X_val)

        )


        c3.metric(

            "Testing Records",

            len(X_test)

        )


        # ====================================================
        # FEATURE SCALING
        # ====================================================

        scaler = StandardScaler()


        scaler.fit(

            X_train[NUMERICAL_COLUMNS]

        )


        def scale_features(data):

            data = data.copy()

            data = data.astype({

                col: "float64"

                for col in NUMERICAL_COLUMNS

            })

            data[NUMERICAL_COLUMNS] = scaler.transform(

                data[NUMERICAL_COLUMNS]

            )

            return data


        X_train = scale_features(X_train)

        X_val = scale_features(X_val)

        X_test = scale_features(X_test)


        # ====================================================
        # CLASS IMBALANCE
        # ====================================================

        class_weight = None


        if balancing_method == "Class Weighting":

            class_weight = "balanced"


        elif balancing_method == "SMOTE-NC":

            try:

                from imblearn.over_sampling import SMOTENC


                categorical_mask = [

                    column in categorical_columns

                    for column in X_train.columns

                ]


                smote = SMOTENC(

                    categorical_features=categorical_mask,

                    random_state=RANDOM_STATE

                )


                X_train, y_train = smote.fit_resample(

                    X_train,

                    y_train

                )


                if not isinstance(X_train, pd.DataFrame):

                    X_train = pd.DataFrame(

                        X_train,

                        columns=X.columns

                    )


            except ImportError:

                st.error(

                    "Add imbalanced-learn to requirements.txt "

                    "to enable SMOTE-NC."

                )

                return


        st.caption(

            f"Training observations before balancing: "

            f"{original_train_size} | "

            f"After balancing: {len(X_train)}"

        )


        # ====================================================
        # CATEGORICAL ENCODING
        # ====================================================

        preprocessor = ColumnTransformer(

            transformers=[

                (

                    "Numerical",

                    "passthrough",

                    NUMERICAL_COLUMNS

                ),

                (

                    "Categorical",

                    OneHotEncoder(

                        handle_unknown="ignore"

                    ),

                    categorical_columns

                )

            ]

        )


        X_train_encoded = preprocessor.fit_transform(

            X_train

        )


        X_val_encoded = preprocessor.transform(

            X_val

        )


        X_test_encoded = preprocessor.transform(

            X_test

        )


        # ====================================================
        # MACHINE LEARNING MODELS
        # ====================================================

        models = {

            "Logistic Regression":

                LogisticRegression(

                    max_iter=1500,

                    random_state=RANDOM_STATE,

                    class_weight=class_weight

                ),


            "Decision Tree":

                DecisionTreeClassifier(

                    max_depth=max_depth,

                    min_samples_leaf=5,

                    random_state=RANDOM_STATE,

                    class_weight=class_weight

                ),


            "Random Forest":

                RandomForestClassifier(

                    n_estimators=n_estimators,

                    max_depth=max_depth,

                    min_samples_leaf=2,

                    max_features="sqrt",

                    random_state=RANDOM_STATE,

                    class_weight=class_weight,

                    n_jobs=-1

                )

        }


        results = {}

        model_probabilities = {}

        validation_scores = {}

        optimal_thresholds = {}


        # ====================================================
        # TRAIN AND EVALUATE ALL MODELS
        # ====================================================

        with st.spinner("Training machine learning models..."):


            for name, model in models.items():


                model.fit(

                    X_train_encoded,

                    y_train

                )


                risk_class_index = list(

                    model.classes_

                ).index(1)


                validation_probability = model.predict_proba(

                    X_val_encoded

                )[:, risk_class_index]


                test_probability = model.predict_proba(

                    X_test_encoded

                )[:, risk_class_index]


                optimal_threshold = calculate_optimal_threshold(

                    y_val,

                    validation_probability

                )


                optimal_thresholds[name] = optimal_threshold


                validation_scores[name] = roc_auc_score(

                    y_val,

                    validation_probability

                )


                if threshold_method == "Optimal Youden Index":

                    threshold = optimal_threshold


                else:

                    threshold = manual_threshold


                model_probabilities[name] = test_probability


                results[name] = calculate_metrics(

                    y_test,

                    test_probability,

                    threshold

                )


                results[name]["Validation ROC-AUC"] = (

                    validation_scores[name]

                )


        # ====================================================
        # MODEL COMPARISON
        # ====================================================

        st.subheader("Comparative Model Performance")


        comparison = pd.DataFrame(results).T


        comparison_columns = [

            "Threshold",

            "Accuracy",

            "Sensitivity",

            "Specificity",

            "Precision",

            "F1 Score",

            "ROC-AUC",

            "Average Precision",

            "Brier Score",

            "Youden Index",

            "Misclassification Cost",

            "Validation ROC-AUC"

        ]


        st.dataframe(

            comparison[comparison_columns].round(4),

            use_container_width=True

        )


        best_model = max(

            validation_scores,

            key=validation_scores.get

        )


        st.success(

            f"Highest validation ROC-AUC: {best_model} "

            f"({validation_scores[best_model]:.4f})"

        )


        st.caption(

            "The preferred model is identified using "

            "validation ROC-AUC, rather than selecting "

            "the highest score from the final test sample."

        )


        # ====================================================
        # PERFORMANCE COMPARISON CHART
        # ====================================================

        st.subheader("Machine Learning Performance Comparison")


        performance_data = comparison[

            [

                "Accuracy",

                "Sensitivity",

                "Specificity",

                "Precision",

                "F1 Score",

                "ROC-AUC"

            ]

        ].reset_index()


        performance_data = performance_data.rename(

            columns={"index": "Model"}

        )


        performance_data = performance_data.melt(

            id_vars="Model",

            var_name="Evaluation Metric",

            value_name="Score"

        )


        fig_comparison = px.bar(

            performance_data,

            x="Evaluation Metric",

            y="Score",

            color="Model",

            barmode="group",

            color_discrete_sequence=[

                "#0d9488",

                "#2563eb",

                "#9333ea"

            ],

            title="Comparison of Classification Models"

        )


        fig_comparison.update_yaxes(

            range=[0, 1.05]

        )


        display_chart(

            fig_comparison,

            height=500

        )


        # ====================================================
        # ROC CURVES
        # ====================================================

        st.subheader("Receiver Operating Characteristic Curve")


        fig_roc = go.Figure()


        for name, probability in model_probabilities.items():


            fpr, tpr, _ = roc_curve(

                y_test,

                probability

            )


            auc_score = results[name]["ROC-AUC"]


            fig_roc.add_trace(

                go.Scatter(

                    x=fpr,

                    y=tpr,

                    mode="lines",

                    name=f"{name} (AUC = {auc_score:.3f})",

                    line=dict(width=2.5)

                )

            )


        fig_roc.add_trace(

            go.Scatter(

                x=[0, 1],

                y=[0, 1],

                mode="lines",

                name="Random Classifier",

                line=dict(

                    color="#64748b",

                    dash="dash"

                )

            )

        )


        fig_roc.update_layout(

            title="ROC Curve Comparison",

            xaxis_title="False Positive Rate",

            yaxis_title="True Positive Rate",

            legend=dict(

                orientation="h",

                y=-0.20

            )

        )


        display_chart(

            fig_roc,

            height=500

        )


        # ====================================================
        # DETAILED MODEL SELECTION
        # ====================================================

        st.subheader("Detailed Model Evaluation")


        selected_model = st.selectbox(

            "Select Machine Learning Model",

            list(models.keys()),

            index=list(models.keys()).index(best_model)

        )


        selected_results = results[selected_model]


        m1, m2, m3, m4 = st.columns(4)


        m1.metric(

            "Accuracy",

            f'{selected_results["Accuracy"] * 100:.2f}%'

        )


        m2.metric(

            "Sensitivity",

            f'{selected_results["Sensitivity"] * 100:.2f}%'

        )


        m3.metric(

            "Specificity",

            f'{selected_results["Specificity"] * 100:.2f}%'

        )


        m4.metric(

            "ROC-AUC",

            f'{selected_results["ROC-AUC"]:.3f}'

        )


        # ====================================================
        # YOUDEN INDEX
        # ====================================================

        st.subheader("Optimal Classification Threshold")


        y1, y2, y3 = st.columns(3)


        y1.metric(

            "Validation Optimal Threshold",

            f"{optimal_thresholds[selected_model]:.4f}"

        )


        y2.metric(

            "Applied Threshold",

            f'{selected_results["Threshold"]:.4f}'

        )


        y3.metric(

            "Test Youden Index",

            f'{selected_results["Youden Index"]:.4f}'

        )


        st.latex(

            r"J = Sensitivity + Specificity - 1"

        )


        # ====================================================
        # CONFUSION MATRIX
        # ====================================================

        st.subheader("Confusion Matrix")


        matrix = [

            [

                selected_results["TN"],

                selected_results["FP"]

            ],

            [

                selected_results["FN"],

                selected_results["TP"]

            ]

        ]


        fig_confusion = px.imshow(

            matrix,

            text_auto=True,

            color_continuous_scale="Blues",

            x=[

                "Predicted Good Credit",

                "Predicted Bad Credit"

            ],

            y=[

                "Actual Good Credit",

                "Actual Bad Credit"

            ],

            title=f"{selected_model} - Confusion Matrix"

        )


        display_chart(

            fig_confusion,

            height=450

        )


        cm1, cm2, cm3, cm4 = st.columns(4)


        cm1.metric(

            "True Positive",

            selected_results["TP"]

        )


        cm2.metric(

            "True Negative",

            selected_results["TN"]

        )


        cm3.metric(

            "False Positive",

            selected_results["FP"]

        )


        cm4.metric(

            "False Negative",

            selected_results["FN"]

        )


        # ====================================================
        # GAIN CHART
        # ====================================================

        st.subheader("Cumulative Gain Chart")


        gain_data = calculate_gain_lift(

            y_test,

            model_probabilities[selected_model]

        )


        fig_gain = go.Figure()


        fig_gain.add_trace(

            go.Scatter(

                x=[0] + gain_data[

                    "Population Percentage"

                ].tolist(),

                y=[0] + gain_data[

                    "Cumulative Gain"

                ].tolist(),

                mode="lines",

                name=selected_model,

                line=dict(

                    width=3,

                    color="#0d9488"

                )

            )

        )


        fig_gain.add_trace(

            go.Scatter(

                x=[0, 100],

                y=[0, 100],

                mode="lines",

                name="Random Selection",

                line=dict(

                    dash="dash",

                    color="#64748b"

                )

            )

        )


        fig_gain.update_layout(

            title="Cumulative Gain Analysis",

            xaxis_title="Population Evaluated (%)",

            yaxis_title="Bad Credit Records Captured (%)"

        )


        display_chart(fig_gain)


        # ====================================================
        # LIFT CHART
        # ====================================================

        st.subheader("Cumulative Lift Chart")


        fig_lift = px.line(

            gain_data,

            x="Population Percentage",

            y="Cumulative Lift",

            title="Lift Over Random Classification"

        )


        fig_lift.update_traces(

            line=dict(

                color="#2563eb",

                width=3

            )

        )


        fig_lift.add_hline(

            y=1,

            line_dash="dash",

            line_color="#64748b",

            annotation_text="Random Classifier"

        )


        display_chart(fig_lift)


        # ====================================================
        # FEATURE IMPORTANCE
        # ====================================================

        st.subheader("Random Forest Feature Importance")


        feature_names = (

            preprocessor.get_feature_names_out()

        )


        rf_importance = models[

            "Random Forest"

        ].feature_importances_


        feature_importance = pd.DataFrame({

            "Feature": feature_names,

            "Importance": rf_importance

        })


        feature_importance = (

            feature_importance

            .sort_values(

                "Importance",

                ascending=False

            )

            .head(15)

        )


        fig_importance = px.bar(

            feature_importance.sort_values("Importance"),

            x="Importance",

            y="Feature",

            orientation="h",

            title="Top 15 Credit Risk Features",

            color_discrete_sequence=["#0d9488"]

        )


        display_chart(

            fig_importance,

            height=600

        )


        st.caption(

            "Feature importance shows the contribution of "

            "encoded variables to the Random Forest model. "

            "It does not establish causality."

        )


        # ====================================================
        # MISCLASSIFICATION COST
        # ====================================================

        st.subheader("Credit Risk Misclassification Cost")


        st.latex(

            r"Cost = 5(FN) + 1(FP)"

        )


        st.write(

            "The original UCI dataset assigns a higher "

            "relative cost to classifying bad credit as "

            "good credit than to the opposite error."

        )


        cost_data = comparison[

            ["Misclassification Cost"]

        ].reset_index()


        cost_data = cost_data.rename(

            columns={"index": "Model"}

        )


        fig_cost = px.bar(

            cost_data,

            x="Model",

            y="Misclassification Cost",

            color="Model",

            text_auto=True,

            title="Relative Misclassification Cost by Model"

        )


        display_chart(

            fig_cost,

            height=400

        )


        st.caption(

            "These are illustrative relative cost units "

            "from the dataset, not actual financial losses "

            "or amounts in rupees."

        )


        # ====================================================
        # DOWNLOAD RESULTS
        # ====================================================

        st.subheader("Download Model Results")


        st.download_button(

            label="Download Model Comparison",

            data=comparison.to_csv(),

            file_name="HRSSGY_Credit_Risk_Comparison.csv",

            mime="text/csv"

        )


        st.download_button(

            label="Download Feature Importance",

            data=feature_importance.to_csv(index=False),

            file_name="HRSSGY_Feature_Importance.csv",

            mime="text/csv"

        )


        st.download_button(

            label="Download Gain and Lift Results",

            data=gain_data.to_csv(index=False),

            file_name="HRSSGY_Gain_Lift_Analysis.csv",

            mime="text/csv"

        )


        # ====================================================
        # ACADEMIC DISCLAIMER
        # ====================================================

        st.divider()


        st.caption(

            "HRSSGY QuantLab | Group 11 | NMIMS Bengaluru"

        )


        st.caption(

            "Faculty Mentor: Dr. Neha Chhabra Roy"

        )


        st.caption(

            "This historical classification model is intended "

            "solely for educational purposes. Its output is not "

            "a calibrated probability of default and must not "

            "be used to approve or reject real loan applicants."

        )


    except Exception as e:

        st.error(

            f"Unable to run Credit Risk Analysis: {e}"

        )
