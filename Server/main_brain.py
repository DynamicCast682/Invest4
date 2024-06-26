import main_pb2


class MainBrain:
  @classmethod
  async def ask_for_permission(cls, position: main_pb2.Position) -> int:
    ...