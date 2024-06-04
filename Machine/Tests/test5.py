hqd_mini = [tuple(map(int, _.split(';'))) for _ in open('9_6__2r76i (2).csv', 'r')]
c = 0
for hqd3 in hqd_mini:
  ma = max(hqd3)
  mi = min(hqd3)
  mid = sum(hqd3) - ma - mi
  if ((ma - mi) > mid) ^ (len(set(hqd3)) == 3):
    c += 1
print(c)
