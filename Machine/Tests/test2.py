import numpy as np
import pandas as pd

isNewBuySignalInt = np.array([0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 0])
isNewSellSignalInt = np.array([0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 1])
# cl = np.linspace(50, 100, len(isNewBuySignalInt))
cl = list(range(len(isNewBuySignalInt)))
cl = pd.Series(cl)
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
