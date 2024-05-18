# import types
#
# import main_pb2
#
# def datetime_time(cls: main_pb2.StartTime):
#   return timecast()
#
# main_pb2.StartTime.datetime_time = types.MethodType()
from tinkoff.invest import Quotation

import main_pb2


def proto_quotation_to_tinkoff_quotation(proto_quotation: main_pb2.ProtoQuotation) -> Quotation:
  return Quotation(proto_quotation.units, proto_quotation.nano)


def tinkoff_quotation_to_proto_quotation(tinkoff_quotation: Quotation) -> main_pb2.ProtoQuotation:
  return main_pb2.ProtoQuotation(tinkoff_quotation.units, tinkoff_quotation.nano)

class UnionQuotation(Quotation, main_pb2.ProtoQuotation):
  ...