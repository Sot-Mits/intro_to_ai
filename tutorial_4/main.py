# Cross validation accuracy = 73.1%

import pandas as pd
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score

class CustomRandomForest:
	#I saw some Python repos structure their code like this instead of having it be a simple script and I'll do it too
    def __init__(self, n_estimators=100, max_features='sqrt', max_samples=0.8,
                 criterion='gini', max_depth=None, min_samples_split=2):
        self.n_estimators = n_estimators
        self.max_features = max_features
        self.max_samples = max_samples
        self.criterion = criterion
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.trees = []
        self.feature_indices = []

    def fit(self, X, y):
        n_samples, n_features = X.shape

        #Determine number of features to use for each tree
        if self.max_features == 'sqrt':
            n_features_per_tree = int(np.sqrt(n_features))
        elif self.max_features == 'log2':
            n_features_per_tree = int(np.log2(n_features))
        else:
            n_features_per_tree = n_features

        #Determine nuumber of samples to use for each tree
        n_samples_per_tree = int(self.max_samples * n_samples)

        self.trees = []
        self.feature_indices = []

        for i in range(self.n_estimators):
            #Bootstrap sampling (with replacement)
            sample_indices = np.random.choice(n_samples, n_samples_per_tree, replace=True)

            #Random feature selection
            feature_indices = np.random.choice(n_features, n_features_per_tree, replace=False)

            X_subset = X.iloc[sample_indices].iloc[:, feature_indices]
            y_subset = y.iloc[sample_indices]

            #Create and train decision tree
            tree = DecisionTreeClassifier(
                criterion=self.criterion,
                max_depth=self.max_depth,
                min_samples_split=self.min_samples_split,
                random_state=42+i
            )
            tree.fit(X_subset, y_subset)

            self.trees.append(tree)
            self.feature_indices.append(feature_indices)

    def predict(self, X):
        predictions = []

        for tree, feature_idx in zip(self.trees, self.feature_indices):
            X_subset = X.iloc[:, feature_idx]
            pred = tree.predict(X_subset)
            predictions.append(pred)

        #Convert to numpy array for easier manipulation
        predictions = np.array(predictions)

        #Majority voting
        final_predictions = []
        for sample_idx in range(predictions.shape[1]):
            votes = predictions[:, sample_idx]
            unique, counts = np.unique(votes, return_counts=True)
            winner = unique[np.argmax(counts)]
            final_predictions.append(winner)

        return np.array(final_predictions)

def custom_cross_validation(model, X, y, k=5):
    """
    Custom cross-validation implementation without using sklearn's CV functions
    """
    n_samples = len(X)
    fold_size = n_samples // k
    indices = np.arange(n_samples)
    np.random.shuffle(indices)

    accuracies = []

    for i in range(k):
        #Split data into training and validationsets
        val_start = i * fold_size
        val_end = (i + 1) * fold_size if i < k - 1 else n_samples

        val_indices = indices[val_start:val_end]
        train_indices = np.concatenate([indices[:val_start], indices[val_end:]])

        X_train, X_val = X.iloc[train_indices], X.iloc[val_indices]
        y_train, y_val = y.iloc[train_indices], y.iloc[val_indices]

        #Train model
        model.fit(X_train, y_train)

        #Make predictions
        y_pred = model.predict(X_val)

        #Calculate accuracy
        accuracy = accuracy_score(y_val, y_pred)
        accuracies.append(accuracy)

        print(f"Fold {i+1} Accuracy: {accuracy:.4f}")

    return np.mean(accuracies), accuracies

def main():
    #Lad data
    try:
        labelled_data = pd.read_excel('dataset_labelled.xlsx')
        unlabelled_data = pd.read_excel('dataset_unlabelled.xlsx')
    except FileNotFoundError:
        print("Please make sure both 'dataset_labelled.xlsx' and 'dataset_unlabelled.xlsx' are in current directory")
        return

    #Prepare labelled data
    X_labelled = labelled_data.drop('Breast cancer type', axis=1)
    y_labelled = labelled_data['Breast cancer type']

    #Remove any rows where target is NaN (unlabelled in labelled dataset).
    mask = ~y_labelled.isna()
    X_labelled = X_labelled[mask]
    y_labelled = y_labelled[mask].astype(int)

    #Prepare unlabelled data (keeping original structure).
    X_unlabelled = unlabelled_data.drop('Breast cancer type', axis=1)

    print(f"Labelled data shape: {X_labelled.shape}")
    print(f"Unlabelled data shape: {X_unlabelled.shape}")
    print(f"Class distribution in labelled data:\n{y_labelled.value_counts().sort_index()}") #My LSP says there's an error but I couldn't induce it

    #Test different models using cross validation
    print("\nCross Validation Results")

    #Test single decision tree
    single_tree = DecisionTreeClassifier(random_state=42)
    single_tree_acc, _ = custom_cross_validation(single_tree, X_labelled, y_labelled, k=5)
    print(f"\nSingle Decision Tree Average CV Accuracy: {single_tree_acc:.4f}")

    #Test random forest with different configurations
    rf_configs = [
        {'n_estimators': 50, 'max_features': 'sqrt', 'max_samples': 0.8},
        {'n_estimators': 100, 'max_features': 'sqrt', 'max_samples': 0.8},
        {'n_estimators': 100, 'max_features': 'log2', 'max_samples': 0.7},
    ]

    best_accuracy = 0
    best_rf = None

    for config in rf_configs:
        print(f"\nTesting RF config: {config}")
        rf = CustomRandomForest(**config)
        rf_acc, fold_accs = custom_cross_validation(rf, X_labelled, y_labelled, k=5)
        print(f"Average CV Accuracy: {rf_acc:.4f}")

        if rf_acc > best_accuracy:
            best_accuracy = rf_acc
            best_config = config

    print(f"\nBest configuration: {best_config}")
    print(f"Best CV Accuracy: {best_accuracy:.4f}")

    #Train final model on all labelled data with best configuration
    print("\nTraining Final Model")
    final_rf = CustomRandomForest(**best_config)
    final_rf.fit(X_labelled, y_labelled)

    #Make predictions on unlabelled data.
    print("\nMaking Predictions on Unlabelled Data")
    predictions = final_rf.predict(X_unlabelled)

    #Create submission file
    submission = unlabelled_data.copy()
    submission['Breast cancer type'] = predictions

    #Save predictions
    submission.to_excel('predictions.xlsx', index=False, sheet_name='Sheet1')
    print("Predictions saved to 'predictions.xlsx'")

    #Print prediction distribution
    unique, counts = np.unique(predictions, return_counts=True)
    print("\nPrediction distribution:")
    for cls, count in zip(unique, counts):
        print(f"Class {cls}: {count} samples")

    #Additional validation: Check if model is overfitting
    print("\nOverfitting Check")
    train_predictions = final_rf.predict(X_labelled)
    train_accuracy = accuracy_score(y_labelled, train_predictions)
    print(f"Training Accuracy: {train_accuracy:.4f}")
    print(f"CV Accuracy: {best_accuracy:.4f}")


if __name__ == "__main__":
    main()
