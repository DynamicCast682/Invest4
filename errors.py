import main_pb2


class PickleParseError:
  ...

class TypeCheckNone:
  ...


class AnyBetween:
  ...

class FigiFindError(Exception):
  ...

class OptionalType:
  def __init__(self, *types):
    self.op_types = types

  def any(self, response):
    for this_type in self.op_types:
      if type(response) is this_type:
        return
    assert False, f"{self.op_types=} {response}"
