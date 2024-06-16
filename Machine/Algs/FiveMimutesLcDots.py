import os
import pickle

from other_vars import PrintTest

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}

class LcFiveMinutesDb:
  folder_path = ''
  file_name = 'lc5_'
  def __init__(self, figi):
    self.figi = figi
    self.current_file_path = f'{self.folder_path}/{self.file_name}{self.figi}.dat'

  def __len__(self):
    return len(self.load())

  def load(self) -> dict:
    if not os.path.exists(self.current_file_path):
      self.__dump_none()
    with open(self.current_file_path, 'rb') as file:
      return pickle.load(file)

  def dump(self, time, day_frame):
    data = self.load()
    if time in data:
      if MESSMODE: print('time already in data')
    data[time] = day_frame
    with open(self.current_file_path, 'wb') as file:
      pickle.dump(data, file)

  def __dump_none(self):
    with open(self.current_file_path, 'wb') as file:
      pickle.dump({}, file)

  def clear(self):
    self.__dump_none()


class FiveMinutesLcDots:
