from typing import Any

from connection_utils import Connection
from errors import OptionalType

Connection.type_check([[1], 2], [[OptionalType(int)], int])