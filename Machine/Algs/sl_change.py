import pickle

input('confirm')
print('start')
with open('sl_fast.dat', 'rb') as file:
  last_ma = pickle.load(file)
with open('sl_fast.dat', 'wb') as file:
  pickle.dump([[4, 17500, 7000], last_ma[1]], file)