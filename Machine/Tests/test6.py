import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

# def move(src, c):
#   return np.concatenate([np.full(c, np.nan), src])[:-c]
#
# print(move(np.array([1, 2, 3], dtype=np.uint32), 1))

# r = np.array([50, -1, 0, -8, -7, -6, 3, 4])
# d = np.concatenate([np.array([np.nan]), np.diff(r)])
# # print(d)
# d[d < 0] = -1
# d[d > 0] = 1
# d[d == 0] = np.nan
# dd = np.concatenate([d[1:], np.array([np.nan])])
#
# print(dd)
# print(d)
# print(dd > d)
# print(2 < np.arange(10))
# ar = np.array([5, 4, 4, 4, 4, 5, 5, 6, 2, 9])
# d = np.concatenate([np.array([np.nan]), np.diff(ar)])
# d = 1 * (d > 0) - 1 * (d < 0)
# w = np.split(d, np.where(d == -1)[0])
# def func(x):
#   wh = np.where(x == 1)[0]
#   if wh.size != 0:
#     return np.arange(x.size) == 0
#   return np.full(x.size, False)
#
#
# # nw = np.apply_along_axis(lambda x: bool(np.where(x == 1)), 0, w[1])
# nw =[(func(x)) for x in w]
# print(d)
# print(w)
# print(nw)
# print(np.concatenate(nw))
# print(np.subtract(np.arange(9.0)))

# f = np.array([np.nan, np.nan, 0, 1, 1, 0, 0, np.nan, np.nan])
# sp = np.split(f, np.where(f == 1)[0])
# print(sp)
# mass_to_concat = [sp[i] * (sp[i] != 0) + sp[i][0] * (sp[i] == 0) for i in range(len(sp))]
# print(mass_to_concat)
# print(d)
# print(np.concatenate( [ for i in range(1, len(d))] ))
from other_vars import *
print(allminuteselect(timecast("2024-02-01 01:59:01"), 5))