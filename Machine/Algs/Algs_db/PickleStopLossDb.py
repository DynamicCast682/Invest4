import datetime
import os.path
import pickle

from other_vars import timeisoformat, save_timecast


# class PredSelect:
#   def __init__(self, pdb, pred):
#     self.pdb: PickleStopLossDb = pdb
#     self.pred = pred
#
#   def __getitem__(self, item):
#     pos = item[0]
#     neg = item[1]
#   def __iadd__(self, other):


class PickleStopLossDb:
  def __init__(self, db_way, pred_list, figi, day):
    self.day = self.time_to_folder_time(day)
    self.db_way = db_way
    self.pred_list = pred_list
    self.figi = figi
    self.figi_folder_way = f'{self.db_way}/{self.figi}'
    self.check_path(self.figi_folder_way)
    # self.pred_select = {pred: PredSelect(self, pred) for pred in self.pred_list}
    self.day_path = f'{self.figi_folder_way}/{self.day}'
    self.check_path(self.day_path)
    self.long_path = f'{self.day_path}/long'
    self.check_path(self.long_path)
    self.short_path = f'{self.day_path}/short'
    self.check_path(self.short_path)

  def time_to_folder_time(self, this_time: datetime.datetime):
    # print(this_time)
    # print(type(this_time))

    return ''.join([(x if x.isdigit() else '_') for x in timeisoformat(save_timecast(this_time))])

  def check_path(self, way):
    if not os.path.exists(way):
      os.mkdir(way)

  def create_all_files(self, order_direction, elements_list):
    input("CONFIRM CREATING")
    print('start')
    all_preds = list(range(-8, 9))
    if order_direction == 'long':
      for pred in all_preds:
        pred_way = f'{self.long_path}/{pred}'
        os.mkdir(pred_way)
        for pos in elements_list:
          pos_way = f'{pred_way}/{pos}'
          os.mkdir(pos_way)
          for neg in elements_list:
            open(f'{pos_way}/{neg}.dat', 'w').close()

  def append_long(self, result_array, pred, pos, neg):
    way = f'{self.long_path}/{pred}/{pos}/{neg}.dat'
    with open(way, 'wb') as file:
      pickle.dump(result_array, file)
  # def
