from google.protobuf import empty_pb2 as _empty_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Iterable as _Iterable, Optional as _Optional

DESCRIPTOR: _descriptor.FileDescriptor

class MachineFigiAndFigiCount(_message.Message):
    __slots__ = ("available_figi_count", "already_used_figi")
    AVAILABLE_FIGI_COUNT_FIELD_NUMBER: _ClassVar[int]
    ALREADY_USED_FIGI_FIELD_NUMBER: _ClassVar[int]
    available_figi_count: int
    already_used_figi: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, available_figi_count: _Optional[int] = ..., already_used_figi: _Optional[_Iterable[str]] = ...) -> None: ...

class ToMachineFigiToUse(_message.Message):
    __slots__ = ("figi",)
    FIGI_FIELD_NUMBER: _ClassVar[int]
    figi: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, figi: _Optional[_Iterable[str]] = ...) -> None: ...

class Candle(_message.Message):
    __slots__ = ("open", "high", "low", "close", "volume", "time")
    OPEN_FIELD_NUMBER: _ClassVar[int]
    HIGH_FIELD_NUMBER: _ClassVar[int]
    LOW_FIELD_NUMBER: _ClassVar[int]
    CLOSE_FIELD_NUMBER: _ClassVar[int]
    VOLUME_FIELD_NUMBER: _ClassVar[int]
    TIME_FIELD_NUMBER: _ClassVar[int]
    open: float
    high: float
    low: float
    close: float
    volume: int
    time: str
    def __init__(self, open: _Optional[float] = ..., high: _Optional[float] = ..., low: _Optional[float] = ..., close: _Optional[float] = ..., volume: _Optional[int] = ..., time: _Optional[str] = ...) -> None: ...
