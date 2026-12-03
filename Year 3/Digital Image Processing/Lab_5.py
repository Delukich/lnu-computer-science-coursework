from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.neural_network import MLPClassifier
from sklearn.cluster import KMeans
from sklearn.metrics import accuracy_score, confusion_matrix

digits = load_digits()

X = digits.data
y = digits.target

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.33,
    random_state=42
)

print("Train size:", X_train.shape)
print("Test size:", X_test.shape)

log_reg = LogisticRegression(max_iter=10000)
gnb = GaussianNB()
mlp = MLPClassifier(
    hidden_layer_sizes=(100,),
    max_iter=300,
    random_state=42
)

log_reg.fit(X_train, y_train)
gnb.fit(X_train, y_train)
mlp.fit(X_train, y_train)

kmeans = KMeans(
    n_clusters=10,
    random_state=42,
    n_init=10
)

kmeans.fit(X_train)

clusters = kmeans.predict(X_test[:10])

print("\nKMeans results:")

for i in range(10):
    print(f"Real digit: {y_test[i]} | Cluster: {clusters[i]}")

y_pred_log = log_reg.predict(X_test)
y_pred_gnb = gnb.predict(X_test)
y_pred_mlp = mlp.predict(X_test)

acc_log = accuracy_score(y_test, y_pred_log)
acc_gnb = accuracy_score(y_test, y_pred_gnb)
acc_mlp = accuracy_score(y_test, y_pred_mlp)

cm_log = confusion_matrix(y_test, y_pred_log)
cm_gnb = confusion_matrix(y_test, y_pred_gnb)
cm_mlp = confusion_matrix(y_test, y_pred_mlp)

print("\nMODEL ACCURACY")
print(f"Logistic Regression: {acc_log:.4f}")
print(f"GaussianNB:          {acc_gnb:.4f}")
print(f"MLPClassifier:       {acc_mlp:.4f}")

print("\nCONFUSION MATRIX - Logistic Regression")
print(cm_log)

print("\nCONFUSION MATRIX - GaussianNB")
print(cm_gnb)

print("\nCONFUSION MATRIX - MLP")
print(cm_mlp)

print("\nCOMPARISON TABLE")
print(f"{'Model':25} {'Accuracy'}")
print("-" * 40)
print(f"{'Logistic Regression':25} {acc_log:.4f}")
print(f"{'GaussianNB':25} {acc_gnb:.4f}")
print(f"{'MLPClassifier':25} {acc_mlp:.4f}")