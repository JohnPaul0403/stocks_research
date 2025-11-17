import model
import engine

scaler_path = "data/scaler.joblib"
model_pred = model.load_model("data/mr_mlp_weigths.pth", "data/model_config.json")

class StrategySpread:
    def __init__(symbols: list[str]):
        pass