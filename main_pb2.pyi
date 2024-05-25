from google.protobuf import empty_pb2 as _empty_pb2
from google.protobuf import struct_pb2 as _struct_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Iterable as _Iterable, Mapping as _Mapping, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class LongShort(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    LONG: _ClassVar[LongShort]
    SHORT: _ClassVar[LongShort]
LONG: LongShort
SHORT: LongShort

class ProtoDatetime(_message.Message):
    __slots__ = ("time",)
    TIME_FIELD_NUMBER: _ClassVar[int]
    time: str
    def __init__(self, time: _Optional[str] = ...) -> None: ...

class MachineFigiAndFigiCount(_message.Message):
    __slots__ = ("available_figi_count", "already_used_figi", "machine_name")
    AVAILABLE_FIGI_COUNT_FIELD_NUMBER: _ClassVar[int]
    ALREADY_USED_FIGI_FIELD_NUMBER: _ClassVar[int]
    MACHINE_NAME_FIELD_NUMBER: _ClassVar[int]
    available_figi_count: int
    already_used_figi: _containers.RepeatedScalarFieldContainer[str]
    machine_name: str
    def __init__(self, available_figi_count: _Optional[int] = ..., already_used_figi: _Optional[_Iterable[str]] = ..., machine_name: _Optional[str] = ...) -> None: ...

class ToMachineFigiToUse(_message.Message):
    __slots__ = ("add_figi", "remove_figi")
    ADD_FIGI_FIELD_NUMBER: _ClassVar[int]
    REMOVE_FIGI_FIELD_NUMBER: _ClassVar[int]
    add_figi: _containers.RepeatedScalarFieldContainer[str]
    remove_figi: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, add_figi: _Optional[_Iterable[str]] = ..., remove_figi: _Optional[_Iterable[str]] = ...) -> None: ...

class FigiAndStartTime(_message.Message):
    __slots__ = ("figi", "start_time")
    FIGI_FIELD_NUMBER: _ClassVar[int]
    START_TIME_FIELD_NUMBER: _ClassVar[int]
    figi: str
    start_time: ProtoDatetime
    def __init__(self, figi: _Optional[str] = ..., start_time: _Optional[_Union[ProtoDatetime, _Mapping]] = ...) -> None: ...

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
    time: ProtoDatetime
    def __init__(self, open: _Optional[float] = ..., high: _Optional[float] = ..., low: _Optional[float] = ..., close: _Optional[float] = ..., volume: _Optional[int] = ..., time: _Optional[_Union[ProtoDatetime, _Mapping]] = ...) -> None: ...

class Position(_message.Message):
    __slots__ = ("pos", "start_price", "end_price", "alg_name", "figi")
    POS_FIELD_NUMBER: _ClassVar[int]
    START_PRICE_FIELD_NUMBER: _ClassVar[int]
    END_PRICE_FIELD_NUMBER: _ClassVar[int]
    ALG_NAME_FIELD_NUMBER: _ClassVar[int]
    FIGI_FIELD_NUMBER: _ClassVar[int]
    pos: LongShort
    start_price: ProtoQuotation
    end_price: ProtoQuotation
    alg_name: str
    figi: str
    def __init__(self, pos: _Optional[_Union[LongShort, str]] = ..., start_price: _Optional[_Union[ProtoQuotation, _Mapping]] = ..., end_price: _Optional[_Union[ProtoQuotation, _Mapping]] = ..., alg_name: _Optional[str] = ..., figi: _Optional[str] = ...) -> None: ...

class ProtoQuotation(_message.Message):
    __slots__ = ("units", "nano")
    UNITS_FIELD_NUMBER: _ClassVar[int]
    NANO_FIELD_NUMBER: _ClassVar[int]
    units: int
    nano: int
    def __init__(self, units: _Optional[int] = ..., nano: _Optional[int] = ...) -> None: ...
