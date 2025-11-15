from pykalman import KalmanFilter
import numpy as np

class StockKalmanFilter:
    def __init__(self, df, x, y, a: int=2, observation_covariance: float=2.0, transition_covariance: float=1e-5):
        self.x = x
        self.y = y
        self.T = len(df)
        self.H = np.hstack([x, np.ones_like(x)]).reshape(self.T, 1, 2)
        self.kf = KalmanFilter(
            transition_matrices=np.eye(a),
            observation_matrices=self.H,
            initial_state_mean=np.zeros(a),
            initial_state_covariance=np.eye(a) * 1e3,
            transition_covariance=np.eye(a) * transition_covariance,
            observation_covariance=observation_covariance
        )
        self.filtered_state_means = []
        self.filtered_state_covariances = []

    def fit_predict(self):
        state_means, _ = self.kf.filter(self.y)
        return state_means

    def fit(self):
        for t in range(self.T):
            if t == 0:
                state_mean, state_covariance = self.kf.initial_state_mean, self.kf.initial_state_covariance
            else:
                state_mean, state_covariance = self.kf.filter_update(
                    self.filtered_state_means[-1],
                    self.filtered_state_covariances[-1],
                    observation=self.y[t],
                    observation_matrix=self.H[t]
                )
            self.filtered_state_means.append(state_mean)
            self.filtered_state_covariances.append(state_covariance)
        self.state_means = np.array(self.filtered_state_means)
        self.state_covariances = np.array(self.filtered_state_covariances)
        return self.state_means
    
    def predict(self, x_new, column: str='MES'):
        for t in range(len(x_new)):
            self.kf.observation_matrices = np.array([[1, -x_new[column][t]]])
            observed_spread = x_new[column][t] * self.state_means[-1][0] + self.state_means[-1][1]
            state_mean, state_covariance = self.kf.filter_update(
                self.state_means[-1],
                self.state_covariances[-1],
                observation=observed_spread,
                observation_matrix=self.kf.observation_matrices
            )

        self.filtered_state_means.append(state_mean)
        self.filtered_state_covariances.append(state_covariance)
        alpha, beta = state_mean
        pred = x_new[column][0] * alpha + beta
        state_means_pred = {'alpha': alpha, 'beta': beta, 'pred': pred}
        return state_means_pred