import numpy as np
import math
import random

class RNGesus:
    def __init__(self, seed:int):
        self._seed = seed

    def get_random(self):
        random.seed(self._seed)
        self._seed+=1
        return random.random()

    def get_random_int(self, max:int):
        return math.floor(max*self.get_random())

    def pop_random(self, vector:np.ndarray, randn:int):
        if randn == len(vector): randn -= 1
        popped = vector[randn]
        vector = np.concatenate((vector[:randn],vector[randn+1:]))
        return popped