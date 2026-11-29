
import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os

from pathlib import Path
from tensorflow.keras.models import load_model
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

# Configure the page
st.set_page_config(
    page_title="Medical IoT Threat Detection",
    layout="wide"
)

st.title("Medical IoT Threat Detection")
st.caption("CS 4371 - Group 4")

st.write(
    "Compare machine learning models used to detect "
    "security threats in medical IoT network traffic."
)

# Locate the results and figures folders
project_dir = Path(__file__).resolve().parent.parent
results_file = project_dir / "results" / "run_summary.csv"
figures_dir = project_dir / "results" / "figures"
models_dir = project_dir / "results" / "models"
train_dir = project_dir / "data" / "train"

# Reconstruct preprocessing using the original training data
@st.cache_resource
def prepare_training_data(train_dir):

    # Find the original training CSV files
    train_files = [
        train_dir / file
        for file in os.listdir(train_dir)
        if file.endswith(".csv")
    ]

    if not train_files:
        raise ValueError("No training CSV files found.")

    # Combine the training files
    train_data = pd.concat(
        [pd.read_csv(file) for file in train_files],
        ignore_index=True
    )

    # Remove columns that are not input features
    features = train_data.drop(
        columns=["Attack_Type", "file"],
        errors="ignore"
    )

    feature_names = features.columns.tolist()

    if len(feature_names) != 45:
        raise ValueError("Expected 45 network traffic features.")

    # Reproduce the original training split
    X_train, X_val = train_test_split(
        features,
        test_size=0.2,
        random_state=42
    )

    # Reconstruct the scaler
    scaler = StandardScaler()
    scaler.fit(X_train)

    return {
        "scaler": scaler,
        "feature_names": feature_names,
        "class_labels": ["Benign", "attack"]
    }

# Load the trained Small CNN
@st.cache_resource
def load_small_cnn(model_path):
    return load_model(model_path, compile=False)


# Load or reconstruct preprocessing information
def get_preprocessing():

    preprocessing_file = (
        models_dir / "small_c2_preprocessing.joblib"
    )

    # Use saved preprocessing if available
    if preprocessing_file.exists():
        return joblib.load(preprocessing_file)

    # Otherwise, reconstruct preprocessing
    if train_dir.exists():
        return prepare_training_data(train_dir)

    raise ValueError("Training data was not found.")


# Prepare uploaded network traffic
def preprocess_traffic(traffic_data, preprocessing):

    scaler = preprocessing["scaler"]
    feature_names = preprocessing["feature_names"]

    # Check for missing features
    missing_features = [
        feature for feature in feature_names
        if feature not in traffic_data.columns
    ]

    if missing_features:
        raise ValueError(
            f"Missing features: {missing_features}"
        )

    # Select features in the correct order
    features = traffic_data[feature_names]
    features = features.apply(pd.to_numeric, errors="raise")

    # Standardize the uploaded traffic
    scaled_data = scaler.transform(features)

    if not np.isfinite(scaled_data).all():
        raise ValueError("Network traffic contains invalid values.")

    # Reshape the data for the CNN
    processed_data = scaled_data.reshape(
        len(scaled_data), len(feature_names), 1
    )

    return processed_data.astype(np.float32)

# Model names used in the results file
model_names = {
    "Original CNN": "original",
    "Medium CNN": "medium",
    "Small CNN": "small",
    "Random Forest (80%)": "rf",
    "Random Forest (100%)": "rf_full"
}

st.divider()

# 1. Model Selection
st.header("Model Selection")

model = st.radio(
    "Select a Model",
    list(model_names.keys())
)

classification = st.radio(
    "Number of Classes",
    [2, 6, 19],
    horizontal=True
)

st.divider()

# 2. Model Performance
st.header("Model Performance")

if results_file.exists():

    results = pd.read_csv(results_file)

    # Find results for the selected model and classification
    selected_results = results[
        (results["model"] == model_names[model]) &
        (results["class_config"] == classification)
    ]

    if not selected_results.empty:

        # Calculate average performance across the runs
        accuracy = selected_results["test_accuracy"].mean()
        precision = selected_results["precision_weighted"].mean()
        recall = selected_results["recall_weighted"].mean()
        f1 = selected_results["f1_macro"].mean()

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Accuracy", f"{accuracy:.2%}")
        col2.metric("Weighted Precision", f"{precision:.2%}")
        col3.metric("Weighted Recall", f"{recall:.2%}")
        col4.metric("Macro F1", f"{f1:.2%}")

        st.caption(
            f"Average results from {len(selected_results)} "
            "previous experimental runs."
        )

    else:
        st.warning("No results found for this configuration.")

else:
    st.error("Results file not found.")

st.divider()

# 3. Model Comparison Charts
st.header("Model Comparison Charts")

# Display the existing charts
charts = {
    "Accuracy and F1-Score": "fig_accuracy_f1",
    "Model Size": "fig_model_size",
    "Inference Time": "fig_inference_time",
    "Model Size vs. Performance": "fig_size_vs_accuracy",
    "Per-Class Recall": "fig_per_class_recall_c19"
}

for title, filename in charts.items():

    st.subheader(title)

    # Find the image regardless of its file extension
    image_files = [
        path for path in figures_dir.glob(filename + ".*")
        if path.suffix.lower() in [".png", ".jpg", ".jpeg", ".webp"]
    ]

    if image_files:
        st.image(str(image_files[0]))
    else:
        st.warning("Chart not found.")

# Display the confusion matrix for the selected model
st.subheader("Confusion Matrix")

confusion_name = (
    f"confusion_{model_names[model]}"
    f"_c{classification}_s1"
)

confusion_files = [
    path for path in figures_dir.glob(confusion_name + ".*")
    if path.suffix.lower() in [".png", ".jpg", ".jpeg", ".webp"]
]

if confusion_files:
    st.image(str(confusion_files[0]))
    st.caption("Confusion matrix from experimental seed 1.")
else:
    st.warning("Confusion matrix not found.")

st.divider()

# 4. Network Traffic Detection
st.header("Network Traffic Detection")

st.write(
    "Upload network traffic to detect whether it is "
    "benign or malicious using the trained Small CNN."
)

st.caption(
    "Live threat detection currently supports "
    "the Small CNN with 2 classes."
)

uploaded_file = st.file_uploader(
    "Upload a network traffic CSV file",
    type=["csv"]
)

traffic_data = None

# Display uploaded network traffic
if uploaded_file is not None:

    try:
        traffic_data = pd.read_csv(uploaded_file)

        st.success("File uploaded successfully.")

        st.write("Network Traffic Preview")
        st.dataframe(traffic_data.head(10))

        st.write("Number of rows:", len(traffic_data))

    except Exception as error:
        st.error(f"Unable to read file: {error}")


# Locate the trained Small CNN
model_files = sorted(
    models_dir.glob("small_c2_s1_*.keras")
)

preprocessing_file = (
    models_dir / "small_c2_preprocessing.joblib"
)

# Check whether the required files are available
if not model_files:
    st.warning("Trained Small CNN not found.")

elif preprocessing_file.exists():
    st.success("Model and preprocessing file found.")

elif train_dir.exists() and any(train_dir.glob("*.csv")):
    st.info(
        "Model and training data found. "
        "Preprocessing can be reconstructed."
    )

else:
    st.warning("Preprocessing and training data not found.")


# Confirm original training data before reconstructing the scaler
confirmed_training_data = False

if not preprocessing_file.exists() and model_files:
    confirmed_training_data = st.checkbox(
        "I have confirmed that the training files and file "
        "order match the original model training run."
    )


# Run threat detection
if st.button("Run Threat Detection"):

    if traffic_data is None or traffic_data.empty:
        st.warning("Please upload a valid CSV file.")

    elif not model_files:
        st.warning("The trained Small CNN is missing.")

    elif (
        not preprocessing_file.exists()
        and not confirmed_training_data
    ):
        st.warning("Please verify the original training data.")

    else:

        try:
            with st.spinner("Analyzing network traffic..."):

                # Load the trained CNN
                cnn = load_small_cnn(str(model_files[0]))

                # Load or reconstruct preprocessing
                preprocessing = get_preprocessing()

                # Prepare uploaded network traffic
                processed_data = preprocess_traffic(
                    traffic_data, preprocessing
                )

                # Make predictions
                predictions = cnn.predict(
                    processed_data,
                    verbose=0
                )

                # Convert predictions to class labels
                predicted_classes = np.argmax(
                    predictions, axis=1
                )

                class_labels = np.array(
                    preprocessing["class_labels"]
                )

                if predictions.shape[1] != len(class_labels):
                    raise ValueError("Model and class labels do not match.")

                labels = class_labels[predicted_classes]

                # Count benign and malicious traffic
                benign_count = int(np.sum(labels == "Benign"))
                attack_count = int(np.sum(labels == "attack"))

                # Create the results table
                detection_results = pd.DataFrame({
                    "Record": range(1, len(labels) + 1),
                    "Prediction": labels,
                    "Confidence": np.max(predictions, axis=1)
                })

            st.success("Threat detection completed!")

            st.caption(f"Model used: {model_files[0].name}")

            st.subheader("Detection Results")

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Records", len(labels))
            col2.metric("Benign Traffic", benign_count)
            col3.metric("Attack Traffic", attack_count)

            # Format confidence as a percentage
            detection_results["Confidence"] = (
                detection_results["Confidence"]
                .map(lambda value: f"{value:.2%}")
            )

            # Display prediction results
            st.dataframe(detection_results)

            # Display a chart of the predictions
            st.bar_chart(
                detection_results["Prediction"].value_counts()
            )

        except Exception as error:
            st.error(f"Threat detection failed: {error}")