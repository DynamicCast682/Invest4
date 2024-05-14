import json

from other_vars import jsoncast, jsondecast, timecast


class TestRegisterMachineDB():
  def load(self, params='', select=''):
    return []

  def dump(self, mass):
    print(mass)


def jsontest(info):
  return jsondecast(jsoncast(info))


print(jsontest(timecast("2024-01-01 01:01:01", tzinfo=False)))