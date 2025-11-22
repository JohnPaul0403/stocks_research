import numpy as np
from collections import deque

class FastKalmanFilter:
    """
    A highly optimized Kalman Filter implementation for pairs trading.
    Tracks the relationship: y = alpha + beta * x + noise
    State vector: [alpha, beta]
    """
    def __init__(self, transition_covariance=1e-5, observation_covariance=2.0, initial_state_covariance=1e3):
        self.delta = transition_covariance
        self.R = observation_covariance  # Observation noise covariance
        
        # State vector [alpha, beta]
        self.state_mean = np.zeros(2)
        
        # State covariance matrix
        self.state_cov = np.eye(2) * initial_state_covariance
        
        # Transition covariance matrix (Process noise)
        self.Q = np.eye(2) * self.delta

    def update(self, x, y):
        """
        Perform one step of the Kalman Filter update.
        x: Independent variable (e.g., SPY price)
        y: Dependent variable (e.g., QQQ price)
        """
        # 1. Prediction Step
        # For a random walk, predicted state is previous state
        # x_{t|t-1} = x_{t-1|t-1}
        # P_{t|t-1} = P_{t-1|t-1} + Q
        self.state_cov = self.state_cov + self.Q

        # 2. Update Step
        # Observation matrix H = [1, x]
        H = np.array([1.0, x])
        
        # Innovation covariance S = H P H^T + R
        # Optimized calculation for scalar S
        # P = [[p00, p01], [p10, p11]]
        # H P = [p00 + x*p10, p01 + x*p11]
        # H P H^T = (p00 + x*p10)*1 + (p01 + x*p11)*x
        
        # Direct matrix multiplication is cleaner and fast enough for 2x2
        # But let's keep it explicit for clarity/optimization potential
        
        # Kalman Gain K = P H^T S^-1
        # Innovation y_tilde = y - H x_{t|t-1}
        
        # Using numpy for matrix ops is generally fast enough for 2x2
        # If profiling shows slowness, we unroll these.
        
        H_mat = H.reshape(1, 2)
        
        # S = H @ P @ H.T + R
        S = H @ self.state_cov @ H.T + self.R
        
        # K = P @ H.T / S
        K = self.state_cov @ H.T / S
        
        # Innovation
        y_pred = H @ self.state_mean
        y_tilde = y - y_pred
        
        # Update state
        self.state_mean = self.state_mean + K * y_tilde
        
        # Update covariance
        # P = (I - K H) P
        # Optimized: P = P - K @ H @ P
        # Since S is scalar here, K @ H is a rank-1 update
        self.state_cov = self.state_cov - np.outer(K, H) @ self.state_cov
        
        return self.state_mean

class SignalGenerator:
    def __init__(self, window_size=20, entry_threshold=2.0, exit_threshold=0.0):
        self.kf = FastKalmanFilter()
        self.window_size = window_size
        self.entry_threshold = entry_threshold
        self.exit_threshold = exit_threshold
        
        # Store recent spreads to calculate Z-score
        self.spreads = deque(maxlen=window_size)
        
    def on_bar(self, x, y):
        """
        Process a new bar of data.
        x: Price of asset A (e.g., SPY)
        y: Price of asset B (e.g., QQQ)
        Returns: Signal ('LONG', 'SHORT', 'FLAT', or None), Metadata
        """
        # Update Kalman Filter
        alpha, beta = self.kf.update(x, y)
        
        # Calculate current spread error
        # Spread = y - (alpha + beta * x)
        # Note: The notebook definition was R_b - (alpha + beta * R_a)
        # But here we are likely using prices or log-prices. 
        # Let's assume prices for now as per standard cointegration, 
        # but if notebook used returns, we should use returns.
        # Notebook said: "Where a is the returns of the lead and b of the follower asset."
        # So we should expect RETURNS as input.
        
        # However, usually KF is run on prices for pairs trading (cointegration).
        # If running on returns, it's beta hedging.
        # Let's stick to the notebook's logic: "a is the returns".
        # Caller must provide returns.
        
        expected_y = alpha + beta * x
        spread = y - expected_y
        
        self.spreads.append(spread)
        
        if len(self.spreads) < self.window_size:
            return None, {}
            
        # Calculate Z-score
        mean_spread = np.mean(self.spreads)
        std_spread = np.std(self.spreads)
        
        if std_spread == 0:
            z_score = 0
        else:
            z_score = (spread - mean_spread) / std_spread
            
        signal = None
        
        # Logic from notebook:
        # Enter long iff Z < -t (Long the spread: Buy Y, Sell X) -> Notebook says "Enter long iff Z < t". 
        # Wait, usually:
        # Spread = Y - beta*X
        # If Spread is low (negative Z), it means Y is cheap relative to X. So Buy Y, Sell X.
        # Notebook says: "Enter long iff Z < t" (assuming t is negative? or t is threshold?)
        # Notebook: "Given a treshold t enter long iff Z < t"
        # Notebook: "Enter short iff Z > t"
        # Notebook: "Flat the position iff -0.5 < Z < 0.5"
        
        # Let's interpret "Long" as Long the Spread (Buy Y, Sell X)
        # And "Short" as Short the Spread (Sell Y, Buy X)
        
        if z_score < -self.entry_threshold:
            signal = "LONG"
        elif z_score > self.entry_threshold:
            signal = "SHORT"
        elif -self.exit_threshold < z_score < self.exit_threshold:
            signal = "FLAT"
            
        return signal, {
            "alpha": alpha,
            "beta": beta,
            "spread": spread,
            "z_score": z_score
        }
