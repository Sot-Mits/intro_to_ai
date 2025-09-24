
import pandas as pd
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score

class CustomRandomForest:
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

        if self.max_features == 'sqrt':
            n_features_per_tree = int(np.sqrt(n_features))
        elif self.max_features == 'log2':
            n_features_per_tree = int(np.log2(n_features))
        else:
            n_features_per_tree = n_features

        n_samples_per_tree = int(self.max_samples * n_samples)

        self.trees = []
        self.feature_indices = []

        for i in range(self.n_estimators):
            sample_indices = np.random.choice(n_samples, n_samples_per_tree, replace=True)

            feature_indices = np.random.choice(n_features, n_features_per_tree, replace=False)

            X_subset = X.iloc[sample_indices].iloc[:, feature_indices]
            y_subset = y.iloc[sample_indices]

            tree = DecisionTreeClassifier(
                criterion=self.criterion,
                max_depth=self.max_depth,
                min_samples_split=self.min_samples_split,
                random_state=42+i
            )
            tree.fit(X_subset, y_subset)

            self.trees.append(tree)
            self.feature_indices.append(feature_indices)

        predictions = []

        for tree, feature_idx in zip(self.trees, self.feature_indices):
            X_subset = X.iloc[:, feature_idx]
            pred = tree.predict(X_subset)
            predictions.append(pred)

        predictions = np.array(predictions)

        final_predictions = []
        for sample_idx in range(predictions.shape[1]):
            votes = predictions[:, sample_idx]
            unique, counts = np.unique(votes, return_counts=True)
            winner = unique[np.argmax(counts)]
            final_predictions.append(winner)

        return np.array(final_predictions)

#Lad data
try:
    labelled_data = pd.read_excel('dataset_labelled.xlsx')
    unlabelled_data = pd.read_excel('dataset_unlabelled.xlsx')
except FileNotFoundError:
    print("Please make sure both 'dataset_labelled.xlsx' and 'dataset_unlabelled.xlsx' are in current directory")
    return

X_labelled = labelled_data.drop('Breast cancer type', axis=1)
y_labelled = labelled_data['Breast cancer type']

mask = ~y_labelled.isna()
X_labelled = X_labelled[mask]
y_labelled = y_labelled[mask].astype(int)

X_unlabelled = unlabelled_data.drop('Breast cancer type', axis=1)

print(f"Labelled data shape: {X_labelled.shape}")
print(f"Unlabelled data shape: {X_unlabelled.shape}")
print(f"Class distribution in labelled data:\n{y_labelled.value_counts().sort_index()}") #My LSP says there's an error but I couldn't induce it

print("\nCross Validation Results")

