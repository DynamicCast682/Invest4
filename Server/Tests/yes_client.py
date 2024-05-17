import asyncio
import datetime
import logging

import grpc
import say_yes_pb2_grpc
import say_yes_pb2
from google.protobuf.timestamp_pb2 import


async def run() -> None:
  async with grpc.aio.insecure_channel("localhost:50051") as channel:
    stub = say_yes_pb2_grpc.SayYesServicesStub(channel)
    # response: say_yes_pb2.YesRes = await stub.SayYes(say_yes_pb2.YesReq(yes_string='client_yes'))
    response = await stub.TimeSend(say_yes_pb2.TimeReq(this_time=datetime.datetime.now()))
    print(response)
  # with grpc.insecure_channel("localhost:50051") as channel:
  #   stub = say_yes_pb2_grpc.SayYesServicesStub(channel)
  #   # response = stub.SayYesStreamRes(
  #   #   say_yes_pb2.YesReq(yes_string='client_yes')
  #   # )
  #
  #   response = stub.SSS(say_yes_pb2.YesReq(yes_string='asdas'))
  #   # response: say_yes_pb2.YesRes = stub.SayYes(say_yes_pb2.YesReq(yes_string='client_yes'))
  #
  #   print(response)

if __name__ == "__main__":
  logging.basicConfig()
  asyncio.run(run())
