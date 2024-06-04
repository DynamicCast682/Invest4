import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

# def move(src, c):
#   return np.concatenate([np.full(c, np.nan), src])[:-c]
#
# print(move(np.array([1, 2, 3], dtype=np.uint32), 1))

r = np.array([50, -1, 0, -8, -7, -6, 3, 4])
d = np.concatenate([np.array([np.nan]), np.diff(r)])
# print(d)
d[d < 0] = -1
d[d > 0] = 1
d[d == 0] = np.nan
dd = np.concatenate([d[1:], np.array([np.nan])])

print(dd)
print(d)
print(dd > d)
# print(np.subtract(np.arange(9.0)))