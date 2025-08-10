"""
Machine Learning Model Trainer.

This module provides a framework for training, evaluating, and saving
machine learning models that can be used for signal generation, confidence
scoring, or other predictive tasks.
"""
import pandas as pd
import lightgbm as lgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib
from typing import Dict, Any, Tuple, List

from src.app_core.logger import logger

class ModelTrainer:
    """
    A class to handle the ML model training lifecycle.
    """
    def __init__(self, model_type: str = 'lightgbm', model_params: Dict[str, Any] = None):
        """
        Initializes the ModelTrainer.

        Args:
            model_type: The type of model to train (e.g., 'lightgbm').
            model_params: Parameters for the model.
        """
        self.model_type = model_type
        self.model_params = model_params or self._get_default_params()
        self.model = None
        logger.info(f"ModelTrainer initialized for model type: {self.model_type}")

    def _get_default_params(self) -> Dict[str, Any]:
        """Returns default parameters for the supported model types."""
        if self.model_type == 'lightgbm':
            return {
                'objective': 'binary',
                'metric': 'binary_logloss',
                'n_estimators': 1000,
                'learning_rate': 0.05,
                'feature_fraction': 0.9,
                'bagging_fraction': 0.8,
                'bagging_freq': 5,
                'verbose': -1,
                'n_jobs': -1,
                'seed': 42,
            }
        # Add other model types here
        return {}

    def _prepare_data(
        self,
        df: pd.DataFrame,
        feature_cols: List[str],
        target_col: str
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Prepares data for training by splitting it into train and test sets.

        Args:
            df: The full DataFrame with features and target.
            feature_cols: List of column names to use as features.
            target_col: The name of the target column.

        Returns:
            A tuple containing X_train, X_test, y_train, y_test.
        """
        logger.info("Preparing data for training...")
        X = df[feature_cols]
        # Binarize the target for classification: 1 if future return > 0, else 0
        y = (df[target_col] > 0).astype(int)

        # We use shuffle=False because time-series data should not be shuffled.
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, shuffle=False
        )
        logger.info(f"Data split into training ({len(X_train)} rows) and testing ({len(X_test)} rows).")
        return X_train, X_test, y_train, y_test

    def train(self, df: pd.DataFrame, feature_cols: List[str], target_col: str):
        """
        Trains the machine learning model.

        Args:
            df: The full DataFrame.
            feature_cols: List of feature column names.
            target_col: Name of the target column.
        """
        X_train, X_test, y_train, y_test = self._prepare_data(df, feature_cols, target_col)

        logger.info(f"Starting training for {self.model_type} model...")

        if self.model_type == 'lightgbm':
            self.model = lgb.LGBMClassifier(**self.model_params)
            self.model.fit(
                X_train, y_train,
                eval_set=[(X_test, y_test)],
                eval_metric='logloss',
                callbacks=[lgb.early_stopping(100, verbose=False)] # Use early stopping
            )
        else:
            raise NotImplementedError(f"Model type '{self.model_type}' is not supported.")

        logger.info("Model training complete.")
        self.evaluate(X_test, y_test)

    def evaluate(self, X_test: pd.DataFrame, y_test: pd.Series):
        """Evaluates the trained model on the test set."""
        if not self.model:
            logger.error("Model is not trained yet. Cannot evaluate.")
            return

        logger.info("Evaluating model performance...")
        y_pred = self.model.predict(X_test)

        accuracy = accuracy_score(y_test, y_pred)
        report = classification_report(y_test, y_pred)

        logger.info(f"Model Accuracy: {accuracy:.4f}")
        logger.info(f"Classification Report:\n{report}")

        # Log feature importances for LightGBM
        if self.model_type == 'lightgbm':
            feature_imp = pd.DataFrame(
                sorted(zip(self.model.feature_importances_, self.model.feature_name_)),
                columns=['Value','Feature']
            )
            logger.info(f"Top 10 Feature Importances:\n{feature_imp.sort_values('Value', ascending=False).head(10)}")

    def save_model(self, filepath: str):
        """
        Saves the trained model artifact to a file.

        Args:
            filepath: The path to save the model file (e.g., 'model.pkl').
        """
        if not self.model:
            logger.error("Model is not trained yet. Cannot save.")
            return

        try:
            joblib.dump(self.model, filepath)
            logger.info(f"Model successfully saved to {filepath}")
        except Exception as e:
            logger.error(f"Failed to save model to {filepath}: {e}", exc_info=True)
