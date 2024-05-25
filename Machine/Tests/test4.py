import numpy as np
import pandas as pd

# data = pd.DataFrame([
#   [1, 2, 4],
#   [4, 5, 6],
#
# ],columns=['a', 'b', 'c'], index=['q', 'w'])

# data = pd.DataFrame(
#   [['val1', 1, 2],
#    ['val2', 3, 4],
#    ['val1', 1, 2]]
#
#   , columns=['a', 'b', 'c'])
# print(data)
# print('-----------------------')
# piv = data.pivot_table(index="a", columns='b', values='c')
# print(piv.head())
# print(x := np.triu(np.ones((5, 5), dtype=np.bool_), k=1))
# x = np.array([1,0,2,0,3,0,4,5,6,7,8])
# ar = np.array([
#   [0, 0, 0, 0, 0, 0],
#   [0, 0, 1, 0, 1, 0]
# ], dtype=np.int16)
# ar = np.concatenate([ar, [[2], [2]]], axis=1)
# print(ar)
#
# t = np.where(ar == 1)
# x = t[0]
# xr = np.concatenate([np.array([np.nan]), x[:-1]])
# y = t[1]
# print(x)
# print(xr)
# print(x == xr)
# dont_repeat = ~(x == xr)
# print(y[dont_repeat])
# a = np.array([12, 543, 657, 87, 4, 32])
# a[[0, 1, 3]] = 0
# print(a[[0, 1, 3]])
d = np.zeros((5, 5))
d[[1, 2], [1, 2]] = np.array([50, 51])
d[3, 4] = np.nan
print(np.nan)
print(np.where(d == 50))