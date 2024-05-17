from google.protobuf import timestamp_pb2 as _timestamp_pb2
from google.protobuf import empty_pb2 as _empty_pb2
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Mapping as _Mapping, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class TimeReq(_message.Message):
    __slots__ = ("this_time",)
    THIS_TIME_FIELD_NUMBER: _ClassVar[int]
    this_time: _timestamp_pb2.Timestamp
    def __init__(self, this_time: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class YesReq(_message.Message):
    __slots__ = ("yes_string",)
    YES_STRING_FIELD_NUMBER: _ClassVar[int]
    yes_string: str
    def __init__(self, yes_string: _Optional[str] = ...) -> None: ...

class YesRes(_message.Message):
    __slots__ = ("yes_string",)
    YES_STRING_FIELD_NUMBER: _ClassVar[int]
    yes_string: str
    def __init__(self, yes_string: _Optional[str] = ...) -> None: ...
