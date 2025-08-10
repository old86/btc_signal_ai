"""
Explainable AI (XAI) Module.

This module provides functionalities to explain the decisions made by the
AI models, enhancing transparency and user trust. It uses libraries like SHAP
to interpret model predictions.
"""
import pandas as pd
import shap
import joblib
from typing import Dict, Any, Optional

from src.app_core.logger import logger

class AIExplainer:
    """
    Provides explanations for AI model predictions.
    """
    def __init__(self, model_path: str, explainer_type: str = 'tree'):
        """
        Initializes the AIExplainer.

        Args:
            model_path: The file path to the trained model artifact.
            explainer_type: The type of SHAP explainer to use ('tree', 'kernel', etc.).
        """
        self.model = self._load_model(model_path)
        self.explainer = self._create_explainer(explainer_type)
        logger.info(f"AIExplainer initialized for model at {model_path}.")

    def _load_model(self, model_path: str):
        """Loads a pre-trained model from a file."""
        try:
            model = joblib.load(model_path)
            logger.debug(f"Model loaded successfully from {model_path}.")
            return model
        except Exception as e:
            logger.error(f"Failed to load model from {model_path}: {e}", exc_info=True)
            raise

    def _create_explainer(self, explainer_type: str):
        """Creates a SHAP explainer based on the model type."""
        if not self.model:
            return None

        logger.debug(f"Creating SHAP explainer of type '{explainer_type}'.")
        if explainer_type == 'tree':
            # TreeExplainer is highly optimized for tree-based models like LightGBM.
            return shap.TreeExplainer(self.model)
        elif explainer_type == 'kernel':
            # KernelExplainer is model-agnostic but slower.
            # It requires a background dataset for approximation.
            # return shap.KernelExplainer(self.model.predict_proba, background_data)
            raise NotImplementedError("KernelExplainer requires a background dataset, which is not implemented in this skeleton.")
        else:
            raise ValueError(f"Unsupported explainer type: {explainer_type}")

    def explain_prediction(self, data_point: pd.DataFrame) -> Optional[Dict[str, Any]]:
        """
        Generates an explanation for a single prediction.

        Args:
            data_point: A single-row DataFrame containing the features for the
                        prediction to be explained.

        Returns:
            A dictionary containing the explanation, including feature contributions,
            or None if an error occurs.
        """
        if not self.explainer:
            logger.error("Explainer is not initialized. Cannot generate explanation.")
            return None

        try:
            # Ensure data_point has the same column order as the training data
            # data_point = data_point[self.model.feature_name_]

            # Calculate SHAP values
            shap_values = self.explainer.shap_values(data_point)

            # For binary classification with TreeExplainer, shap_values is a list of two arrays.
            # We are interested in the values for the "positive" class (class 1).
            shap_values_for_positive_class = shap_values[1]

            # The base value is the average model output over the training data.
            base_value = self.explainer.expected_value[1]

            # Get the model's prediction for this data point
            prediction_proba = self.model.predict_proba(data_point)[0][1]

            # Map feature names to their SHAP values
            feature_contributions = {
                feature: value
                for feature, value in zip(data_point.columns, shap_values_for_positive_class[0])
            }

            # Sort features by the magnitude of their contribution
            sorted_contributions = sorted(
                feature_contributions.items(),
                key=lambda item: abs(item[1]),
                reverse=True
            )

            explanation = {
                "prediction_probability": float(prediction_proba),
                "base_value": float(base_value),
                "top_features": sorted_contributions[:5], # Top 5 contributing features
            }

            logger.info(f"Successfully generated explanation for prediction.")
            return explanation

        except Exception as e:
            logger.error(f"Failed to generate SHAP explanation: {e}", exc_info=True)
            return None
