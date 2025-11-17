import numpy as np
import joblib
import json
import torch
import torch.nn as nn

class MeanReversionMLP(nn.Module):
    def __init__(self, input_size: int = 20, hidden_size: int = 32, dropout: int = 0.2):
        # Learnable paramter theta, which indicates the spedd of a mean reversion
        super().__init__()
        self.theta = nn.Parameter(torch.tensor(0.1))

        # Mean net
        self.mu = nn.Sequential(
            nn.Linear(input_size, hidden_size),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_size, 1)
        )

        # std net
        self.std = nn.Sequential(
            nn.Linear(input_size, hidden_size),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_size, 1)
        )

        # Momentum net
        self.momentum = nn.Sequential(
            nn.Linear(input_size, hidden_size),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_size, 1)
        )

        # Volatility Scale
        self.beta = nn.Parameter(torch.tensor(1.0))

        # Momentum Scale
        self.alpha = nn.Parameter(torch.tensor(0.05))

    @torch.no_grad()
    def predict(self, sample, features, scaler):
        # Model on eval mode
        self.eval()
        pred = self(sample, features)

        pred = pred.reshape(1, 1).numpy().flatten()
        data = np.array(
            list(pred) +
            list(pred) +
            list(features.numpy()[0])
        ).reshape(1, -1)
        pred = scaler.inverse_transform(data)

        return pred[0, 0]

    def forward(self, x, features):
        x = x.unsqueeze(-1)
        # Parameters
        mu = self.mu(features)
        std_factor = self.std(features)
        std = self.theta + self.beta * std_factor
        momentum = self.momentum(features)

        # Equation
        mean_reversion = std * (mu - x)
        momentum_factor = momentum * self.alpha

        expected_value = x + mean_reversion + momentum_factor

        return expected_value
    
def load_model(path: str, path_config: str):
    with open(path_config, "r") as f:
        config = json.load(f)
    model = MeanReversionMLP(hidden_size=config["hiddem_dim"], dropout=config["dropout"])
    model.load_state_dict(torch.load(path, weights_only=True))

    return model
    
def make_prediction(sample, scaler_path: int, model):
    scaler = joblib.load(scaler_path)
    sample = scaler.transform(sample.reshape(1, -1))
    X = np.array([sample[0, 0]])
    sample = sample[0, 2:]

    X = torch.tensor(X, dtype=torch.float32).reshape(1, 1)
    sample = torch.tensor(sample, dtype=torch.float32).reshape(1, 20)

    return model.predict(X, sample, scaler)