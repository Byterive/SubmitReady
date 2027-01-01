"""Read the size of PNG, JPEG, GIF and WebP images and check they are whole.

Standard library only. Nothing here decodes pixels.
"""
import struct

PNG_SIG = b"\x89PNG\r\n\x1a\n"
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}
FONT_EXT = {".ttf", ".otf", ".woff", ".woff2"}


def kind(data):
    if data.startswith(PNG_SIG):
        return "png"
    if data.startswith(b"\xff\xd8"):
        return "jpeg"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    return None


def is_complete(data):
    """True if the bytes are a whole PNG, JPEG, GIF or WebP file (judged by its start and end)."""
    k = kind(data)
    if k == "png":
        return data[-12:-4] == b"\x00\x00\x00\x00IEND"
    if k == "jpeg":
        return data.rstrip(b"\0")[-2:] == b"\xff\xd9"
    if k == "gif":
        return data.rstrip(b"\0")[-1:] == b";"
    if k == "webp":
        return len(data) >= 12 and struct.unpack("<I", data[4:8])[0] + 8 <= len(data)
    return False


def size(data):
    """(width, height) of an image, or None if the size can't be read."""
    k = kind(data)
    try:
        if k == "png" and data[12:16] == b"IHDR":
            return struct.unpack(">II", data[16:24])
        if k == "gif":
            return struct.unpack("<HH", data[6:10])
        if k == "webp":
            chunk = data[12:16]
            if chunk == b"VP8 ":
                w, h = struct.unpack("<HH", data[26:30])
                return w & 0x3FFF, h & 0x3FFF
            if chunk == b"VP8L":
                b = data[21:25]
                w = 1 + (((b[1] & 0x3F) << 8) | b[0])
                h = 1 + (((b[3] & 0xF) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
                return w, h
            if chunk == b"VP8X":
                w = 1 + int.from_bytes(data[24:27], "little")
                h = 1 + int.from_bytes(data[27:30], "little")
                return w, h
        if k == "jpeg":
            i = 2
            while i + 9 < len(data):
                if data[i] != 0xFF:
                    i += 1
                    continue
                marker = data[i + 1]
                if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                    i += 2
                    continue
                length = struct.unpack(">H", data[i + 2:i + 4])[0]
                if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                    h, w = struct.unpack(">HH", data[i + 5:i + 9])
                    return w, h
                i += 2 + length
    except (struct.error, IndexError):
        return None
    return None
