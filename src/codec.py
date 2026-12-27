"""Binary-compatible LibSerialize v1 + LibDeflate (!WA:2!) codec and deterministic UID generator.

Matches the exact wire format used by ForeverAuras 1.4.78 (WeakAuras2 Transmission.lua):
    "!WA:2!" + LibDeflate:EncodeForPrint(LibDeflate:CompressDeflate(LibSerialize:Serialize(table), {level=9}))
"""

from __future__ import annotations

import hashlib
import math
import struct
import zlib
from typing import Any

SERIALIZATION_VERSION = 1

# LibDeflate EncodeForPrint / DecodeForPrint 6-bit alphabet
PRINT_ALPHABET = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789()"
PRINT_REV = {ch: idx for idx, ch in enumerate(PRINT_ALPHABET)}

# LibSerialize v1 embedded types (bits 3..4 when (b & 3) == 2)
EMB_STRING = 0
EMB_TABLE = 1
EMB_ARRAY = 2
EMB_MIXED = 3

# LibSerialize v1 reader indices (upper 5 bits when (b & 7) == 0)
IDX_NIL = 0
IDX_NUM_16_POS = 1
IDX_NUM_16_NEG = 2
IDX_NUM_24_POS = 3
IDX_NUM_24_NEG = 4
IDX_NUM_32_POS = 5
IDX_NUM_32_NEG = 6
IDX_NUM_64_POS = 7
IDX_NUM_64_NEG = 8
IDX_NUM_FLOAT = 9
IDX_NUM_FLOATSTR = 10
IDX_NUM_FLOATSTR_NEG = 11
IDX_BOOL_T = 12
IDX_BOOL_F = 13
IDX_STR_8 = 14
IDX_STR_16 = 15
IDX_STR_24 = 16
IDX_TABLE_8 = 17
IDX_TABLE_16 = 18
IDX_TABLE_24 = 19
IDX_ARRAY_8 = 20
IDX_ARRAY_16 = 21
IDX_ARRAY_24 = 22
IDX_MIXED_8 = 23
IDX_MIXED_16 = 24
IDX_MIXED_24 = 25
IDX_STRINGREF_8 = 26
IDX_STRINGREF_16 = 27
IDX_STRINGREF_24 = 28
IDX_TABLEREF_8 = 29
IDX_TABLEREF_16 = 30
IDX_TABLEREF_24 = 31


def encode_for_print(data: bytes) -> str:
    """LibDeflate:EncodeForPrint compatible base64 encoding."""
    out: list[str] = []
    n = len(data)
    i = 0
    while i + 3 <= n:
        v = data[i] | (data[i + 1] << 8) | (data[i + 2] << 16)
        out.append(PRINT_ALPHABET[v & 63])
        out.append(PRINT_ALPHABET[(v >> 6) & 63])
        out.append(PRINT_ALPHABET[(v >> 12) & 63])
        out.append(PRINT_ALPHABET[(v >> 18) & 63])
        i += 3
    rem = n - i
    if rem == 2:
        v = data[i] | (data[i + 1] << 8)
        out.append(PRINT_ALPHABET[v & 63])
        out.append(PRINT_ALPHABET[(v >> 6) & 63])
        out.append(PRINT_ALPHABET[(v >> 12) & 63])
    elif rem == 1:
        v = data[i]
        out.append(PRINT_ALPHABET[v & 63])
        out.append(PRINT_ALPHABET[(v >> 6) & 63])
    return "".join(out)


def decode_for_print(text: str) -> bytes:
    """LibDeflate:DecodeForPrint compatible base64 decoding."""
    text = text.strip()
    out = bytearray()
    n = len(text)
    i = 0
    while i < n:
        chunk = text[i : i + 4]
        i += 4
        v = 0
        for shift_idx, ch in enumerate(chunk):
            if ch not in PRINT_REV:
                raise ValueError(f"Invalid EncodeForPrint character: {ch!r}")
            v |= PRINT_REV[ch] << (6 * shift_idx)
        if len(chunk) == 4:
            out.append(v & 0xFF)
            out.append((v >> 8) & 0xFF)
            out.append((v >> 16) & 0xFF)
        elif len(chunk) == 3:
            out.append(v & 0xFF)
            out.append((v >> 8) & 0xFF)
        elif len(chunk) == 2:
            out.append(v & 0xFF)
        else:
            raise ValueError("Truncated EncodeForPrint trailing byte")
    return bytes(out)


def _req_bytes(value: int) -> int:
    if value < 256:
        return 1
    if value < 65536:
        return 2
    if value < 16777216:
        return 3
    raise ValueError(f"Object size/reference limit exceeded: {value}")


def _req_bytes_num(value: int) -> int:
    if value < 256:
        return 1
    if value < 65536:
        return 2
    if value < 16777216:
        return 3
    if value < 4294967296:
        return 4
    return 7


class _LibSerializer:
    def __init__(self) -> None:
        self.buf = bytearray()
        self.str_refs: dict[bytes, int] = {}

    def _write_int(self, value: int, length: int) -> None:
        self.buf.extend(value.to_bytes(length, "big", signed=False))

    def _write_tag(self, idx: int) -> None:
        self.buf.append(idx << 3)

    def _write_embedded(self, emb_type: int, count: int) -> None:
        # bits: [count:4][emb_type:2][10]
        self.buf.append((count << 4) | (emb_type << 2) | 2)

    def _write_nil(self) -> None:
        self._write_tag(IDX_NIL)

    def _write_bool(self, val: bool) -> None:
        self._write_tag(IDX_BOOL_T if val else IDX_BOOL_F)

    def _write_number(self, val: int | float) -> None:
        if isinstance(val, int) and not isinstance(val, bool):
            if 0 <= val <= 127:
                self.buf.append((val << 1) | 1)
                return
            if -4095 <= val <= 4095:
                if val >= 0:
                    packed = (val << 4) | 4
                else:
                    packed = ((-val) << 4) | 12
                self.buf.append(packed & 0xFF)
                self.buf.append((packed >> 8) & 0xFF)
                return
            neg = val < 0
            aval = -val if neg else val
            req = _req_bytes_num(aval)
            if req == 2:
                self._write_tag(IDX_NUM_16_NEG if neg else IDX_NUM_16_POS)
            elif req == 3:
                self._write_tag(IDX_NUM_24_NEG if neg else IDX_NUM_24_POS)
            elif req == 4:
                self._write_tag(IDX_NUM_32_NEG if neg else IDX_NUM_32_POS)
            else:
                self._write_tag(IDX_NUM_64_NEG if neg else IDX_NUM_64_POS)
            self._write_int(aval, req)
            return

        # Float handling: check if whole number representable as integer
        fval = float(val)
        if math.isfinite(fval) and fval.is_integer() and abs(fval) < (1 << 53):
            self._write_number(int(fval))
            return

        self._write_tag(IDX_NUM_FLOAT)
        self.buf.extend(struct.pack(">d", fval))

    def _write_string(self, val: str) -> None:
        raw = val.encode("utf-8")
        if raw in self.str_refs:
            ref = self.str_refs[raw]
            req = _req_bytes(ref)
            self._write_tag(IDX_STRINGREF_8 + req - 1)
            self._write_int(ref, req)
            return
        length = len(raw)
        if length < 16:
            self._write_embedded(EMB_STRING, length)
        else:
            req = _req_bytes(length)
            self._write_tag(IDX_STR_8 + req - 1)
            self._write_int(length, req)
        self.buf.extend(raw)
        if length > 2:
            self.str_refs[raw] = len(self.str_refs) + 1

    def _write_list(self, seq: list[Any]) -> None:
        count = len(seq)
        if count < 16:
            self._write_embedded(EMB_ARRAY, count)
        else:
            req = _req_bytes(count)
            self._write_tag(IDX_ARRAY_8 + req - 1)
            self._write_int(count, req)
        for item in seq:
            self.write(item)

    def _write_dict(self, mapping: dict[Any, Any]) -> None:
        # Filter out None values (Lua tables cannot store nil values)
        items = [(k, v) for k, v in mapping.items() if v is not None]

        # Detect contiguous 1..N integer array prefix (Lua mixed tables, e.g. triggers)
        int_keys = {
            k for k, _ in items if isinstance(k, int) and not isinstance(k, bool) and k >= 1
        }
        array_count = 0
        while (array_count + 1) in int_keys:
            array_count += 1

        array_vals = [mapping[i] for i in range(1, array_count + 1)]
        map_pairs = [
            (k, v)
            for k, v in items
            if not (
                isinstance(k, int)
                and not isinstance(k, bool)
                and 1 <= k <= array_count
            )
        ]
        map_count = len(map_pairs)

        if array_count > 0 and map_count == 0:
            self._write_list(array_vals)
            return

        if array_count > 0 and map_count > 0:
            if array_count <= 4 and map_count <= 4:
                c = ((map_count - 1) << 2) | (array_count - 1)
                self._write_embedded(EMB_MIXED, c)
            else:
                req = max(_req_bytes(array_count), _req_bytes(map_count))
                self._write_tag(IDX_MIXED_8 + req - 1)
                self._write_int(array_count, req)
                self._write_int(map_count, req)
            for val in array_vals:
                self.write(val)
            for k, v in map_pairs:
                self.write(k)
                self.write(v)
            return

        # Pure map (including empty table)
        if map_count < 16:
            self._write_embedded(EMB_TABLE, map_count)
        else:
            req = _req_bytes(map_count)
            self._write_tag(IDX_TABLE_8 + req - 1)
            self._write_int(map_count, req)
        for k, v in map_pairs:
            self.write(k)
            self.write(v)

    def write(self, obj: Any) -> None:
        if obj is None:
            self._write_nil()
        elif isinstance(obj, bool):
            self._write_bool(obj)
        elif isinstance(obj, (int, float)):
            self._write_number(obj)
        elif isinstance(obj, str):
            self._write_string(obj)
        elif isinstance(obj, (list, tuple)):
            self._write_list(list(obj))
        elif isinstance(obj, dict):
            self._write_dict(obj)
        else:
            raise TypeError(f"Unsupported type for LibSerialize: {type(obj).__name__}")

    def serialize(self, obj: Any) -> bytes:
        self.buf.append(SERIALIZATION_VERSION)
        self.write(obj)
        return bytes(self.buf)


class _LibDeserializer:
    def __init__(self, data: bytes) -> None:
        self.data = data
        self.pos = 0
        self.str_refs: list[str] = []
        self.tbl_refs: list[Any] = []

    def _read_bytes(self, n: int) -> bytes:
        end = self.pos + n
        if end > len(self.data):
            raise ValueError(f"Unexpected EOF at {self.pos} reading {n} bytes")
        chunk = self.data[self.pos : end]
        self.pos = end
        return chunk

    def _read_byte(self) -> int:
        b = self.data[self.pos]
        self.pos += 1
        return b

    def _read_int(self, n: int) -> int:
        return int.from_bytes(self._read_bytes(n), "big", signed=False)

    def _read_string(self, length: int) -> str:
        raw = self._read_bytes(length)
        s = raw.decode("utf-8", errors="surrogateescape")
        if length > 2:
            self.str_refs.append(s)
        return s

    def _read_table(self, count: int) -> dict[Any, Any]:
        tbl: dict[Any, Any] = {}
        self.tbl_refs.append(tbl)
        for _ in range(count):
            k = self.read()
            v = self.read()
            tbl[k] = v
        return tbl

    def _read_array(self, count: int) -> list[Any]:
        arr: list[Any] = []
        self.tbl_refs.append(arr)
        for _ in range(count):
            arr.append(self.read())
        return arr

    def _read_mixed(self, array_count: int, map_count: int) -> dict[Any, Any]:
        tbl: dict[Any, Any] = {}
        self.tbl_refs.append(tbl)
        for i in range(1, array_count + 1):
            tbl[i] = self.read()
        for _ in range(map_count):
            k = self.read()
            v = self.read()
            tbl[k] = v
        return tbl

    def read(self) -> Any:
        val = self._read_byte()

        if val % 2 == 1:
            return (val - 1) // 2

        if val % 4 == 2:
            typ = (val - 2) // 4
            count = typ // 4
            typ = typ % 4
            if typ == EMB_STRING:
                return self._read_string(count)
            if typ == EMB_TABLE:
                return self._read_table(count)
            if typ == EMB_ARRAY:
                return self._read_array(count)
            if typ == EMB_MIXED:
                return self._read_mixed((count % 4) + 1, (count // 4) + 1)
            raise ValueError(f"Unknown embedded type: {typ}")

        if val % 8 == 4:
            hi = self._read_byte()
            packed = (hi << 8) | val
            if val % 16 == 12:
                return -((packed - 12) // 16)
            return (packed - 4) // 16

        idx = val // 8
        if idx == IDX_NIL:
            return None
        if idx == IDX_NUM_16_POS:
            return self._read_int(2)
        if idx == IDX_NUM_16_NEG:
            return -self._read_int(2)
        if idx == IDX_NUM_24_POS:
            return self._read_int(3)
        if idx == IDX_NUM_24_NEG:
            return -self._read_int(3)
        if idx == IDX_NUM_32_POS:
            return self._read_int(4)
        if idx == IDX_NUM_32_NEG:
            return -self._read_int(4)
        if idx == IDX_NUM_64_POS:
            return self._read_int(7)
        if idx == IDX_NUM_64_NEG:
            return -self._read_int(7)
        if idx == IDX_NUM_FLOAT:
            return struct.unpack(">d", self._read_bytes(8))[0]
        if idx == IDX_NUM_FLOATSTR:
            return float(self._read_bytes(self._read_byte()).decode("ascii"))
        if idx == IDX_NUM_FLOATSTR_NEG:
            return -float(self._read_bytes(self._read_byte()).decode("ascii"))
        if idx == IDX_BOOL_T:
            return True
        if idx == IDX_BOOL_F:
            return False
        if idx == IDX_STR_8:
            return self._read_string(self._read_byte())
        if idx == IDX_STR_16:
            return self._read_string(self._read_int(2))
        if idx == IDX_STR_24:
            return self._read_string(self._read_int(3))
        if idx == IDX_TABLE_8:
            return self._read_table(self._read_byte())
        if idx == IDX_TABLE_16:
            return self._read_table(self._read_int(2))
        if idx == IDX_TABLE_24:
            return self._read_table(self._read_int(3))
        if idx == IDX_ARRAY_8:
            return self._read_array(self._read_byte())
        if idx == IDX_ARRAY_16:
            return self._read_array(self._read_int(2))
        if idx == IDX_ARRAY_24:
            return self._read_array(self._read_int(3))
        if idx == IDX_MIXED_8:
            return self._read_mixed(self._read_byte(), self._read_byte())
        if idx == IDX_MIXED_16:
            return self._read_mixed(self._read_int(2), self._read_int(2))
        if idx == IDX_MIXED_24:
            return self._read_mixed(self._read_int(3), self._read_int(3))
        if idx == IDX_STRINGREF_8:
            return self.str_refs[self._read_byte() - 1]
        if idx == IDX_STRINGREF_16:
            return self.str_refs[self._read_int(2) - 1]
        if idx == IDX_STRINGREF_24:
            return self.str_refs[self._read_int(3) - 1]
        if idx == IDX_TABLEREF_8:
            return self.tbl_refs[self._read_byte() - 1]
        if idx == IDX_TABLEREF_16:
            return self.tbl_refs[self._read_int(2) - 1]
        if idx == IDX_TABLEREF_24:
            return self.tbl_refs[self._read_int(3) - 1]
        raise ValueError(f"Unknown LibSerialize reader index: {idx}")

    def deserialize(self) -> Any:
        version = self._read_byte()
        if version != SERIALIZATION_VERSION:
            raise ValueError(f"Unsupported LibSerialize version: {version}")
        return self.read()


def serialize_lua(obj: Any) -> bytes:
    """Serialize Python object to LibSerialize v1 bytes."""
    return _LibSerializer().serialize(obj)


def deserialize_lua(raw: bytes) -> Any:
    """Deserialize LibSerialize v1 bytes to Python object."""
    return _LibDeserializer(raw).deserialize()


def encode_wa_string(transmit_table: dict[str, Any]) -> str:
    """Encode a ForeverAuras/WeakAuras transmit dict into a !WA:2!... import string."""
    serialized = serialize_lua(transmit_table)
    comp = zlib.compressobj(level=9, method=zlib.DEFLATED, wbits=-15)
    compressed = comp.compress(serialized) + comp.flush()
    return "!WA:2!" + encode_for_print(compressed)


def decode_wa_string(import_string: str) -> Any:
    """Decode a !WA:2!... import string back into a Python dict."""
    s = import_string.strip()
    if not s.startswith("!WA:2!"):
        raise ValueError("Expected import string starting with !WA:2!")
    compressed = decode_for_print(s[6:])
    raw = zlib.decompress(compressed, -15)
    return deserialize_lua(raw)


def stable_uid(seed: str) -> str:
    """Generate a deterministic 11-char WeakAuras/ForeverAuras UID from a seed string.

    Uses only alphanumeric characters matching WeakAuras.GenerateUniqueID().
    Keeping UIDs stable allows ForeverAuras to update imported packs in-place.
    """
    uid_alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    chars: list[str] = []
    for i in range(11):
        val = (digest[i * 2] << 8) | digest[i * 2 + 1]
        chars.append(uid_alphabet[val % len(uid_alphabet)])
    return "".join(chars)
