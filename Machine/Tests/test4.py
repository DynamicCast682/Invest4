# import numpy as np
# import pandas as pd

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
# d = np.zeros((5, 5))
# d[[1, 2], [1, 2]] = np.array([50, 51])
# d[3, 4] = np.nan
# print(np.nan)
# print(np.where(d == 50))
# print(np.triu(np.ones((3, 2), dtype=np.bool_), k=1))
# a = np.repeat([np.eye(5, 5)], repeats=3, axis=0)
# b = np.array([1, 2, 3])
# z = np.repeat([np.repeat([b], repeats=5, axis=0)], repeats=6, axis=0)
# z[0][1][0] = 2
# z[0][2][0] = 3
# print(z)
# print('-------------')
# print(z.T)
# a = np.eye(5, 5)
# v = np.repeat([a.T], repeats=6, axis=0)
#
# print(v)

# m = 3
# n = 2
# block = np.array([
#     [1, 2],
#     [3, 5],
#     [6, 9]
#   ])
# z = np.repeat(block, repeats=n, axis=1)
# print(z)
# print(np.resize(z, (m, n, n)))
# k = np.repeat([a.T], repeats=3, axis=0)
# print(k.T)
# k = np.array([1, 2, 3])
# print(np.repeat([k, k + 1], repeats=3, axis=1))

# f = np.linspace(0, 19, 5)
# print(f.astype(dtype=np.int64))
# f = np.array([
#   [1, 2],
#   [3, 4]
# ])
# f[[
#   [0, 0],
#   [0, 1]
# ]] = 50
# print(f)

import cupy as np

f = np.array([
  [[1, 2, 56],
   [3, 4, 546]],

  [[6, 51, 81],
   [30, 40, 657]],

])
print(f.sum(axis=0))
# x = np.array([[1], [2], [3]])
#
# y = np.array([4, 5, 6])
#
# d = np.broadcast_to(y, (3, 4))
# print(d)
# class Test1:
#   def __init__(self):
#     ...
#   def __getitem__(self, *item):
#     print(item)
#   def __setitem__(self, key, value):
# print(Test1()[1])
# h = np.arange(0, 2000)
# for i in range(0, 2000, 19):
#   print(i * 0.01, h[i:i + 19]*0.01)
# k = np.array([
#   ['1', '2', '66'],
#   ['3', '4', '88']
# ])
# v=np.roll(f, 1)
# print(v)
# v[:1] = np.nan
# print(v)
# print(np.where(f == 1))
# print(np.roll(np.array([1, 2, 3]), 1))
# print(f.shape)
# print(np.flip(f, axis=2))
# print(f.sum(axis=2))
# d = np.repeat(f, rep  eats=3, axis=1)
# print(d)
# print('---------------------')
# g = np.resize(d, (2, 2, 3))
# print(g)
