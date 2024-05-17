

import grpc

import main_pb2
import main_pb2_grpc




async def client_start():
  async with grpc.aio.insecure_channel('localhost:50051') as channel:
    stub = main_pb2_grpc.FigiDistributionStub(channel)
