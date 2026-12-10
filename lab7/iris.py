"""Python side of Lab 7: train IrisNet in PyTorch, export it to ONNX, check it and the cross-entropy.

The network and the training loop are those of the handout (4 → 16 → ReLU → 3, Adam, 150 epochs,
`CrossEntropyLoss`). One step is added from the handout's own "production nuances": the features are
standardized, and the scaler (mean and scale of the training set) is saved next to the model as JSON,
so the C# program applies exactly the same transform before `session.Run`.
"""

from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from configs.cfg import ARTIFACTS_DIR

DATA_DIR = ARTIFACTS_DIR / "lab7"
MODEL_PATH = DATA_DIR / "iris_model.onnx"
SCALER_PATH = DATA_DIR / "iris_scaler.json"
TEST_PATH = DATA_DIR / "iris_test.json"  # the held-out rows, read by the C# program in --batch mode
INPUT_NAME = "input"
OUTPUT_NAME = "output"
CLASS_NAMES = ("Iris Setosa", "Iris Versicolor", "Iris Virginica")
FEATURES = ("sepal length, cm", "sepal width, cm", "petal length, cm", "petal width, cm")
SEED = 42
EPOCHS = 150


@dataclass
class Split:
    x_train: np.ndarray
    x_test: np.ndarray
    y_train: np.ndarray
    y_test: np.ndarray


@dataclass
class Scaler:
    mean: np.ndarray
    scale: np.ndarray

    def transform(self, x: np.ndarray) -> np.ndarray:
        return ((np.asarray(x, dtype=np.float32) - self.mean) / self.scale).astype(np.float32)

    def save(self, path: Path = SCALER_PATH) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"mean": self.mean.tolist(), "scale": self.scale.tolist(), "features": FEATURES}, indent=2))
        return path

    @classmethod
    def load(cls, path: Path = SCALER_PATH) -> "Scaler":
        data = json.loads(path.read_text())
        return cls(np.array(data["mean"], dtype=np.float32), np.array(data["scale"], dtype=np.float32))


@dataclass
class TrainReport:
    epochs: int
    first_loss: float
    last_loss: float
    train_accuracy: float
    test_accuracy: float
    seconds: float
    model_bytes: int

    def __str__(self) -> str:
        return (
            f"{self.epochs} epochs in {self.seconds:.1f} s, loss {self.first_loss:.3f} → {self.last_loss:.3f}, "
            f"accuracy train {self.train_accuracy:.0%}, test {self.test_accuracy:.0%}; "
            f"{MODEL_PATH.name} {self.model_bytes / 1024:.1f} KiB"
        )


def load_split() -> Split:
    from sklearn.datasets import load_iris
    from sklearn.model_selection import train_test_split

    iris = load_iris()
    x = iris.data.astype(np.float32)  # OnnxRuntime in C# expects float32 (DenseTensor<float>)
    y = iris.target.astype(np.int64)
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=SEED)
    return Split(x_train, x_test, y_train, y_test)


def fit_scaler(x_train: np.ndarray) -> Scaler:
    from sklearn.preprocessing import StandardScaler

    scaler = StandardScaler().fit(x_train)
    return Scaler(scaler.mean_.astype(np.float32), scaler.scale_.astype(np.float32))


def make_net():
    import torch.nn as nn

    class IrisNet(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.fc1 = nn.Linear(4, 16)
            self.relu = nn.ReLU()
            self.fc2 = nn.Linear(16, 3)

        def forward(self, x):
            x = self.relu(self.fc1(x))
            return self.fc2(x)

    return IrisNet()


def train_and_export() -> TrainReport:
    """Train on standardized features, export to ONNX with a dynamic batch axis, save the scaler and the test rows."""
    import torch
    import torch.nn as nn
    import torch.optim as optim

    started = time.perf_counter()
    torch.manual_seed(SEED)
    split = load_split()
    scaler = fit_scaler(split.x_train)
    x_train = torch.tensor(scaler.transform(split.x_train))
    y_train = torch.tensor(split.y_train)

    model = make_net()
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.01)
    losses = []
    for _epoch in range(EPOCHS):
        optimizer.zero_grad()
        loss = criterion(model(x_train), y_train)
        loss.backward()
        optimizer.step()
        losses.append(loss.item())

    model.eval()  # no Dropout/BatchNorm here, but the handout's rule: export in evaluation mode
    with torch.no_grad():
        train_acc = float((model(x_train).argmax(1) == y_train).float().mean())
        test_logits = model(torch.tensor(scaler.transform(split.x_test)))
        test_acc = float((test_logits.argmax(1) == torch.tensor(split.y_test)).float().mean())

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for name in ("onnxscript", "onnx_ir", "torch.onnx"):  # the exporter's optimizer talks at INFO
        logging.getLogger(name).setLevel(logging.ERROR)
    batch = torch.export.Dim("batch_size", min=1, max=4096)
    torch.onnx.export(
        model,
        (torch.randn(1, 4, dtype=torch.float32),),
        str(MODEL_PATH),
        input_names=[INPUT_NAME],  # the C# code looks the tensors up by these names
        output_names=[OUTPUT_NAME],
        dynamic_shapes={"x": {0: batch}},  # torch 2.9+: replaces the handout's dynamic_axes
        dynamo=True,
        verbose=False,
        external_data=False,  # one file: weights inside iris_model.onnx, nothing to forget when copying to C#
    )
    scaler.save()
    TEST_PATH.write_text(json.dumps({"x": split.x_test.tolist(), "y": split.y_test.tolist(), "logits": test_logits.numpy().tolist()}))
    return TrainReport(EPOCHS, losses[0], losses[-1], train_acc, test_acc, time.perf_counter() - started, MODEL_PATH.stat().st_size)


def ensure_model() -> Path:
    if not (MODEL_PATH.exists() and SCALER_PATH.exists() and TEST_PATH.exists()):
        train_and_export()
    return MODEL_PATH


def describe_graph(path: Path = MODEL_PATH) -> dict:
    """Inputs, outputs, opset and operators of the exported graph, after the ONNX checker."""
    import onnx

    model = onnx.load(str(path))
    onnx.checker.check_model(model)

    def shape(value) -> list[str | int]:
        return [dim.dim_param or dim.dim_value for dim in value.type.tensor_type.shape.dim]

    return {
        "inputs": {value.name: shape(value) for value in model.graph.input},
        "outputs": {value.name: shape(value) for value in model.graph.output},
        "opset": max(item.version for item in model.opset_import if item.domain in ("", "ai.onnx")),
        "ops": sorted({node.op_type for node in model.graph.node}),
        "initializers": len(model.graph.initializer),
    }


_SESSION = None


def session():
    """One InferenceSession per process: it is the heavy object (graph load and optimization)."""
    global _SESSION
    if _SESSION is None:
        import onnxruntime as ort

        _SESSION = ort.InferenceSession(str(ensure_model()), providers=["CPUExecutionProvider"])
    return _SESSION


def reset_session() -> None:
    global _SESSION
    _SESSION = None


def predict_logits(rows) -> np.ndarray:
    """Raw features (cm) → logits with onnxruntime in Python, the same graph as the C# program runs."""
    x = Scaler.load().transform(np.atleast_2d(np.asarray(rows, dtype=np.float32)))
    return session().run([OUTPUT_NAME], {INPUT_NAME: x})[0]


def softmax(logits: np.ndarray) -> np.ndarray:
    shifted = np.exp(logits - logits.max(axis=-1, keepdims=True))
    return shifted / shifted.sum(axis=-1, keepdims=True)


def cross_entropy(logits: np.ndarray, labels: np.ndarray) -> float:
    """H(y, ŷ) = −Σ y_i log ŷ_i with one-hot y: the minus log-probability of the right class, averaged."""
    probabilities = softmax(np.asarray(logits, dtype=np.float64))
    return float(-np.log(probabilities[np.arange(len(labels)), labels]).mean())


def load_test() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    data = json.loads(ensure_model().parent.joinpath(TEST_PATH.name).read_text())
    return np.array(data["x"], dtype=np.float32), np.array(data["y"], dtype=np.int64), np.array(data["logits"], dtype=np.float32)


if __name__ == "__main__":
    print(train_and_export())
    print(describe_graph())
