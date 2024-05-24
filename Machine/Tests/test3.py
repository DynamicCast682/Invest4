import numpy as np
import pandas as pd

# m = np.array([50, 51, 52, 53, 56, 59, 123])
# fr = pd.Series([m, m, m, m, m, m, m])
# print(fr - m)
r = np.array([np.arange(0, 9, 1)])

mat = np.repeat(r, repeats=3, axis=0)
zer = np.zeros((5, 5))
zer[1, 2] = 50
print(zer)
t = np.arange(-8, 9, 1)
print(np.sum(zer, axis=1))
# print(zer < t)
# p = fr[[False, False, False, False, False, True, True]]
# fr = pd.DataFrame([
#   [1, 2],
#   [3, 4]
# ], columns=['a', 'b'])
# # fr['a'].iloc[1] = 46
# # print(fr['a'].iat[1])
# d = fr.iloc[-1]
# print(d.to_numpy())
# d = pd.DataFrame([d], columns=['a', 'b'])
# print(d)
# print(pd.concat([fr, d], axis=0))
