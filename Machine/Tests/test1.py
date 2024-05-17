
class MyMeta(type):
  async def __new__(cls, *args, **kwargs):
    print(args)
    print(f"{cls.t=}")
    return super().__new__(*args, **kwargs)
  def __call__(cls, *args, **kwargs):
    print(f"{cls.t=}")
    return super().__call__(*args, **kwargs)

class Test1(metaclass=MyMeta):
  t = 2

class Test2:
  ...

class Test3:
  ...

d = Test1()
print(d.t)