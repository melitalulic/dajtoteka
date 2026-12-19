import hashlib
import hmac


HASH_SIZE = hashlib.sha256().digest_size


def calculate_chunk_hash(chunk):
    return hashlib.sha256(chunk).digest()


def verify_chunk_hash(chunk, expected_hash):
    actual_hash = calculate_chunk_hash(chunk)
    return hmac.compare_digest(actual_hash, expected_hash)