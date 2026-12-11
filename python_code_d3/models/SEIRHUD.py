from math import floor

import numpy as np
import pandas as pd
import pylab
import time
from scipy.integrate import solve_ivp
from scipy.optimize import brute, minimize


class Model:
    def __init__(self, alpha, beta, gamma, population, imported):
        self.alpha = alpha
        self.beta = beta
        self.gamma = gamma
        self.population = population
        self.imported = imported

    def dSdt(self, t, s, i):
        return - self.beta[floor(t)] * s * i / self.population

    def dEdt(self, t, s, i, e):
        first_term = self.beta[floor(t)] * s * i / self.population
        second_term = - self.alpha * e
        return first_term + second_term

    def dIdt(self, i, e):
        first_term = self.alpha * e
        second_term = - self.gamma * i
        return first_term + second_term

    def dRdt(self, t, i):
        return self.gamma * i + self.imported[floor(t)]

    def setBeta(self, lower_bound, window_size, new_beta):
        for index in range(lower_bound, lower_bound + window_size):
            self.beta[index] = new_beta

    def rhs(self, t, y):  # right hand side
        s = y[0]
        e = y[1]
        i = y[2]
        r = y[3]
        return np.array([self.dSdt(t, s, i), self.dEdt(t, s, i, e),
                         self.dIdt(i, e), self.dRdt(t, i)])


class ReportedError:
    def __init__(self, reported_data, max_day):
        self.reported_data = reported_data
        self.max_day = max_day

    def evaluate(self, reported_simulation):
        error = 0
        for index in range(0, self.max_day):
            error += (self.reported_data[index] - reported_simulation[index]) ** 2
        error /= self.max_day
        return error


class Optimizable:
    def __init__(self, model, reported_data, initial_population, max_day):
        self.model = model
        self.reported_data = reported_data
        self.initial_population = initial_population
        self.max_day = max_day
        self.initial_r = reported_data[0]

    def cost(self, x):  # funcion de costo
        s_0 = self.initial_population - x[0] - x[1] - self.initial_r
        e_0 = x[0]
        i_0 = x[1]
        r_0 = self.initial_r
        solution = solve_ivp(self.model.rhs,
                             (0, self.max_day),  # max_day [dia]
                             np.array([s_0, e_0, i_0, r_0]),
                             'RK45', t_eval=range(0, self.max_day))
        error_measurement = ReportedError(self.reported_data, self.max_day)
        error = error_measurement.evaluate(solution.y[3])
        return error

class Optimizable2: # TODO Better naming
    def __init__(self, model, reported_data, initial_population, time_moving_window, M, k,
                 s_0, e_0, i_0, r_0):
        self.model = model
        self.reported_data = reported_data
        self.initial_population = initial_population
        self.time_moving_window = time_moving_window
        self.M = M
        self.k = k
        self.s_0 = s_0
        self.e_0 = e_0
        self.i_0 = i_0
        self.r_0 = reported_data[0]

    def cost(self, x):
        simulation_time = self.time_moving_window + self.M
        self.model.setBeta(self.k, self.time_moving_window, x[0])
        solution = solve_ivp(self.model.rhs,
                             (0, simulation_time),
                             np.array([self.s_0, self.e_0, self.i_0, self.r_0]),
                             'RK45', t_eval=range(0, simulation_time))
        error_measurement = ReportedError(self.reported_data, simulation_time)
        error = error_measurement.evaluate(solution.y[3])
        return error

def main_proto():
    data = pd.read_csv('../../data/DatosMazzolenni.csv')
    data = data.fillna(0)
    print(data)

    data_ext = data['Exterior']
    data_tot = data['total confirmados']
    print(f'len(total confirmados): {len(data_tot)}')

    M = 10
    max_day = 13

    alpha = 1 / 3
    beta = [0.25] * (max_day + M+2)
    gamma = 1 / 10
    initial_population = 7e6

    error_evolution = []
    last_beta = None

    e_0 = 4.0
    i_0 = 6.0
    r_0 = data_tot[0]
    s_0 = initial_population - e_0 - i_0 - r_0

    model = Model(alpha, beta, gamma, initial_population, data_ext)

    for k in range(0, M):  # k in [0, M)
        # to_minimize = Optimizable(model, data_tot, initial_population, max_day)
        # (self, model, reported_data, initial_population, time_moving_window, M, s_0, e_0, i_0, r_0)
        to_minimize = Optimizable2(model, data_tot, initial_population, max_day, M, k, s_0, e_0, i_0, r_0)

        optimized_initial_state = minimize(to_minimize.cost, [1],  # TODO make initial seed random
                                           bounds=[(0, 20)],
                                           method='trust-constr')

        optimal_beta = optimized_initial_state.x[0]
        model.setBeta(k, max_day, optimal_beta)

        last_beta = model.beta

        print(f'k = {k}')
        # print(optimized_initial_state)
        print(f'error = {optimized_initial_state.fun}, x = {optimized_initial_state.x[0]}')

        # error_evolution.append(optimized_initial_state.fun)
        # e0_evolution.append(optimized_initial_state.x[0])
        # i0_evolution.append(optimized_initial_state.x[1])

    solution = solve_ivp(model.rhs,
                         (0, max_day + M),
                         np.array([s_0, e_0, i_0, r_0]),
                         'RK45', t_eval=range(0, max_day + M))

    # solution = solve_ivp(model.rhs,
    #                     (0, max_day + M),
    #                     np.concatenate(
    #                         ([initial_population], optimized_initial_state.x, [data_tot[0]])
    #                     ),
    #                      'RK45')

    pylab.plot(solution.y[3], '-*', label='theoretical curve')
    pylab.plot(data_tot[:max_day + M], label='real curve')
    pylab.legend()
    pylab.show()

    # figure, axis = pylab.subplots(3)
    # figure.suptitle(f'Beta = {beta}')
    # axis[0].plot(range(5, len(error_evolution) + 5), error_evolution)
    # axis[0].set_title('Error')
    # axis[1].plot(range(5, len(e0_evolution) + 5), e0_evolution)
    # axis[1].set_title('e0')
    # axis[2].plot(range(5, len(i0_evolution) + 5), i0_evolution)
    # axis[2].set_title('i0')
    #
    # pylab.savefig(f'plot_error_e0_i0_beta_equals_{beta}.png')
    # pylab.show()


def main():
    data = pd.read_csv('../../data/DatosMazzolenni.csv')
    data = data.fillna(0)
    print(data)

    data_ext = data['Exterior']
    data_tot = data['total confirmados']
    print(f'len(total confirmados): {len(data_tot)}')

    alpha = 1 / 3
    beta = 0.25
    gamma = 1 / 10
    initial_population = 7e6
    s_0 = initial_population - 1
    e_0 = 0
    i_0 = 1
    r_0 = 0
    model = Model(alpha, beta, gamma, initial_population, data_ext)

    max_day = 13

    start_time = time.time()  # Timer start time
    solution = solve_ivp(model.rhs,
                         (0, max_day),  # t [dia]
                         np.array([s_0, e_0, i_0, r_0]),
                         'RK45', t_eval=range(0, max_day))
    stop_time = time.time()  # Timer stop time
    print(f'Total Time: {stop_time - start_time}')  # ~0.005s
    print(solution)

    error_measurement = ReportedError(data_tot, max_day)

    print(f'Reported Real: {data_tot[0:13]}')
    print(f'Reported Simulation: {solution.y[3][0:13]}')
    print(f'Error: {error_measurement.evaluate(solution.y[3])}')

    pylab.plot(solution.t, solution.y[3], '-*')
    pylab.plot(data_tot)
    pylab.show()


if __name__ == '__main__':
    main_proto()

# Current usage: $python ./SEIRHUD.py
