import json
from base64 import b64decode, b64encode
from binascii import Error as Base64Error
from secrets import token_bytes

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt


MAGIC = b"NXPROFILE\x01"
SALT_SIZE = 16
NONCE_SIZE = 12
HEADER_SIZE = len(MAGIC) + SALT_SIZE + NONCE_SIZE
MAX_BACKUP_LENGTH = 1_400_000


class BackupError(ValueError):
    pass


def cipher(passphrase, salt):
    key = Scrypt(salt=salt, length=32, n=2**17, r=8, p=1).derive(passphrase.encode())
    return AESGCM(key)


def seal(profile, passphrase):
    salt = token_bytes(SALT_SIZE)
    nonce = token_bytes(NONCE_SIZE)
    header = MAGIC + salt + nonce
    data = json.dumps(profile, ensure_ascii=False, separators=(",", ":")).encode()
    return b64encode(header + cipher(passphrase, salt).encrypt(nonce, data, header)).decode("ascii")


def unseal(backup, passphrase):
    try:
        raw = b64decode(backup.strip(), validate=True)
    except (Base64Error, ValueError):
        raise BackupError("Choose a valid NEXAPLYX encrypted profile file.") from None
    if not raw.startswith(MAGIC) or len(raw) < HEADER_SIZE + 16:
        raise BackupError("This profile file uses an unsupported format.")
    header = raw[:HEADER_SIZE]
    salt = header[len(MAGIC):len(MAGIC) + SALT_SIZE]
    nonce = header[-NONCE_SIZE:]
    try:
        return json.loads(cipher(passphrase, salt).decrypt(nonce, raw[HEADER_SIZE:], header))
    except (InvalidTag, ValueError):
        raise BackupError("Could not open the profile file. Check the passphrase and file.") from None
