import datetime

import numpy as np
import pandas as pd
from advanced_ta.LorentzianClassification.Classifier import LorentzianClassification
from pandas import Timestamp

from DataBasesStruct.stocks_database import StockDataBase
from Machine.Algs.first_prediction_alg import PredictionAlgInstruments
from other_vars import selected_one, dayselect, PrintTest, DataBaseInfo

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(message_available=MESSMODE)
le = PrintTest(log_available=LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}


# class LCBigDotsDB:
#   columns
class LCBigDots(PredictionAlgInstruments):
  def __init__(self,
               figi: str,
               figi_frame: pd.DataFrame):
    self.figi = figi
    self.frame = figi_frame

  def check_ready_explore(self, *, explore_size=100, is_last_day_check=True) -> bool:
    self.now_day = dayselect(datetime.datetime.now())
    self.days: pd.Series = self.frame['time'][self.frame['time'] < self.now_day].apply(
      lambda x: dayselect(x)).drop_duplicates()
    self.explore_days = self.days.sort_values(ascending=False).iloc[:explore_size]
    self.ready_to_explore = len(self.explore_days) == explore_size
    if is_last_day_check:
      self.ready_to_explore = dayselect(datetime.datetime.now()) dayselect(self.frame['time'].max())
    return self.ready_to_explore

  def explore(self, *, days_size=20, explore_size=100):
    if not self.ready_to_explore:
      return

    for day in self.explore_days:
      print(f'{day=}')
      moved_frame = self.move_lc_df(self.frame, below_time=day + datetime.timedelta(days=1))
      lc_frame = LorentzianClassification(moved_frame).data
      del moved_frame
      lc_day_frame = self.select_day(lc_frame, day, start_bias=datetime.timedelta(hours=1))
      del lc_frame
      self.lc_big_dots(lc_day_frame)
      if MESSMODE: print('end day')
      input()

  def lc_big_dots(self, day_frame):
    # print(day_frame)
    f_time = day_frame['time']

    time_not_buy = Timestamp(f_time.max() - datetime.timedelta(hours=1))
    trade_time: pd.Series = (f_time <= time_not_buy)
    not_trade_time: pd.Series = ~trade_time
    last_trade_index = trade_time[not_trade_time].index[0]
    last_close_price = day_frame['close'].iloc[last_trade_index]

    day_frame = day_frame[trade_time]
    f_time = f_time[trade_time]
    cl = day_frame['close']

    isNewBuySignalInt = pd.Series(day_frame['isNewBuySignal'], dtype=np.int32)
    isNewSellSignalInt = pd.Series(day_frame['isNewSellSignal'], dtype=np.int32)

    isNewBuySignal: pd.Series = isNewBuySignalInt * day_frame['close']
    isNewSellSignal: pd.Series = isNewSellSignalInt * day_frame['close']

    isNewBuySignalInt = pd.Series(isNewBuySignalInt)
    isNewSellSignalInt = pd.Series(isNewSellSignalInt)

    isNewBuySignal = isNewBuySignalInt * cl
    isNewSellSignal = isNewSellSignalInt * cl

    # print(isNewSellSignal.to_numpy().tolist())
    # print(isNewBuySignal.to_numpy().tolist())

    Signal = isNewBuySignal + isNewSellSignal
    Mask: pd.Series = Signal != 0

    BuyMask = isNewBuySignalInt[Mask]
    ResetBuyIndex = BuyMask.reset_index(drop=True)

    BuySplit = pd.Series(np.split(ResetBuyIndex.to_numpy(), ResetBuyIndex[ResetBuyIndex == 0].index.to_numpy() + 1))
    BuyRanges = BuySplit.map(lambda x: x * (np.arange(len(x)) + 1))
    BuySignalBoolMask = np.concatenate(BuyRanges)

    SellMask = isNewSellSignalInt[Mask]
    ResetSellIndex = SellMask.reset_index(drop=True)

    SellSplit = pd.Series(np.split(ResetSellIndex.to_numpy(), ResetSellIndex[ResetSellIndex == 0].index.to_numpy() + 1))
    SellRanges = SellSplit.map(lambda x: x * (np.arange(len(x)) + 1))
    SellSignalBoolMask = np.concatenate(SellRanges)
    SellSignalBoolMask = -SellSignalBoolMask

    BuyPrice = isNewBuySignal[Mask].reset_index(drop=True)
    SellPrice = isNewSellSignal[Mask].reset_index(drop=True)

    UnionPrice = BuyPrice + SellPrice
    DiffUnionPrice = UnionPrice.diff()
    ResultDiff = DiffUnionPrice.iloc[1:] * (SellSignalBoolMask + BuySignalBoolMask)[:-1]
    print(ResultDiff.sum())


if __name__ == '__main__':
  figi = 'bbg006l8g4h1'
  stocks_db_info = DataBaseInfo(*['127.0.0.1', 3306, 'root', 'mysql_pass', 'stocks_candles'], StockDataBase.columns,
                                StockDataBase.types)
  figi_db = StockDataBase(figi, database_info=stocks_db_info)
  frame = pd.DataFrame(figi_db.load(), columns=StockDataBase.columns)
  mp = LCBigDots(figi, frame)

  print(mp.check_ready_explore(is_last_day_check=True))
  mp.explore()
