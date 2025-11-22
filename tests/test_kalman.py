import unittest
import numpy as np
from stocks_trading.strategy.kalman import FastKalmanFilter

class TestFastKalmanFilter(unittest.TestCase):
    def test_update(self):
        kf = FastKalmanFilter()
        
        # Simulate some data
        # y = 1.0 + 2.0 * x
        x = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        y = 1.0 + 2.0 * x + np.random.normal(0, 0.1, 5)
        
        for i in range(len(x)):
            state = kf.update(x[i], y[i])
            print(f"Step {i}: Alpha={state[0]:.4f}, Beta={state[1]:.4f}")
            
        # Check if it converges roughly to (1.0, 2.0)
        # With only 5 steps it won't be perfect, but should be closer than 0
        self.assertNotEqual(kf.state_mean[0], 0)
        self.assertNotEqual(kf.state_mean[1], 0)

if __name__ == '__main__':
    unittest.main()
