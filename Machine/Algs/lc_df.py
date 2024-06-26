import os.path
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


class LCDFDB:
  def __init__(self, figi):
    self.figi = figi

  def __len__(self):
    return len(self.load())

  def load(self) -> dict:
    path = f'LCDF/lc_df_db_{self.figi}.dat'
    if not os.path.exists(path):
      self.__dump_none()
    with open(path, 'rb') as file:
      return pickle.load(file)

  def dump(self, time, day_frame):
    data = self.load()
    if time in data:
      if MESSMODE: print('time already in data')
    data[time] = day_frame
    with open(f'LCDF/lc_df_db_{self.figi}.dat', 'wb') as file:
      pickle.dump(data, file)

  def __dump_none(self):
    with open(f'LCDF/lc_df_db_{self.figi}.dat', 'wb') as file:
      pickle.dump({}, file)

  def clear(self):
    self.__dump_none()
