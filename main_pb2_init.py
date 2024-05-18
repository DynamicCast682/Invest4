# import types
#
# import main_pb2
#
# def datetime_time(cls: main_pb2.StartTime):
#   return timecast()
#
# main_pb2.StartTime.datetime_time = types.MethodType()
import tinkoff.invest

import main_pb2


class UnionQuotation(tinkoff.invest.Quotation, main_pb2.ProtoQuotation):
  ...