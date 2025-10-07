import utils

def key_expansion(key: str) -> str:
    """
    Expand the 10-bit key into 8-bit keys.

    Args:
        key_1 (str): The 10-bit key.
        key_2 (str): The 10-bit key.

    Returns:
        tuple: The two expanded 8-bit keys.
    """
    key_1 = utils.P_10(key)
    key_1 = ''.join(utils.LeftShift_1(key_1[0:5])) + ''.join(utils.LeftShift_1(key_1[5:]))
    key_1 = utils.P_8(key_1)

    key_2 = utils.P_10(key)
    key_2 = ''.join(utils.LeftShift_2(key_2[0:5])) + ''.join(utils.LeftShift_2(key_2[5:]))
    key_2 = utils.P_8(key_2)
    return key_1, key_2

def f_k(key: str, ciphertext: str) -> str:
    """
    Apply the second 8-bit key to the ciphertext.

    Args:
        key (str): The 8-bit key.
        ciphertext (str): The ciphertext.

    Returns:
        str: The plaintext.
    """
    ciphertext_R = ciphertext[4:]
    ciphertext_R = utils.EPBox(ciphertext_R)
    ciphertext_R = utils.XOR(ciphertext_R, key)
    ciphertext_R = utils.SBox_1(ciphertext_R[0:4]) + utils.SBox_2(ciphertext_R[4:])
    ciphertext_R = utils.SPBox(ciphertext_R)
    ciphertext = utils.XOR(ciphertext[0:4], ciphertext_R) +ciphertext[4:]
    return ciphertext

def encrypt(plaintext: str, key: str) -> str:
    """
    Encrypt the plaintext using S-DES.

    Args:
        plaintext (str): The plaintext.
        key_1 (str): The 8-bit key.
        key_2 (str): The 8-bit key.

    Returns:
        str: The ciphertext.
    """
    key_1, key_2 = key_expansion(key)
    plaintext = utils.IP(plaintext)
    plaintext = f_k(key_1, plaintext)
    plaintext = plaintext[4:] + plaintext[0:4]
    plaintext = f_k(key_2, plaintext)
    plaintext = utils.IP_inverse(plaintext)
    return plaintext

def decrypt(ciphertext: str, key: str) -> str:
    """
    Decrypt the ciphertext using S-DES.

    Args:
        ciphertext (str): The ciphertext.
        key_1 (str): The 8-bit key.
        key_2 (str): The 8-bit key.

    Returns:
        str: The plaintext.
    """
    key_1, key_2 = key_expansion(key)
    ciphertext = utils.IP(ciphertext)
    ciphertext = f_k(key_2, ciphertext)
    ciphertext = ciphertext[4:] + ciphertext[0:4]
    ciphertext = f_k(key_1, ciphertext)
    ciphertext = utils.IP_inverse(ciphertext)
    return ciphertext


def encrypt_ascii(plaintext: str, key: str) -> str:
    """
    Encrypt ASCII plaintext by S-DES per 1-byte block.

    Args:
        plaintext (str): ASCII text (each char will be treated as one 8-bit block).
        key (str): 10-bit key string consisting of '0' and '1'.

    Returns:
        str: Encrypted ASCII string (may contain non-printable characters).
    """
    if not isinstance(plaintext, str):
        raise ValueError("encrypt_ascii expects a string")
    if not isinstance(key, str) or len(key) != 10 or set(key) - {'0', '1'}:
        raise ValueError("Key must be a 10-bit binary string")
    result_chars = []
    for ch in plaintext:
        bits = format(ord(ch), '08b')
        enc_bits = encrypt(bits, key)
        result_chars.append(chr(int(enc_bits, 2)))
    return ''.join(result_chars)


def decrypt_ascii(ciphertext: str, key: str) -> str:
    """
    Decrypt ASCII ciphertext produced by encrypt_ascii.

    Args:
        ciphertext (str): ASCII text where each char encodes one 8-bit block.
        key (str): 10-bit key string consisting of '0' and '1'.

    Returns:
        str: Decrypted ASCII plaintext.
    """
    if not isinstance(ciphertext, str):
        raise ValueError("decrypt_ascii expects a string")
    if not isinstance(key, str) or len(key) != 10 or set(key) - {'0', '1'}:
        raise ValueError("Key must be a 10-bit binary string")
    result_chars = []
    for ch in ciphertext:
        bits = format(ord(ch), '08b')
        dec_bits = decrypt(bits, key)
        result_chars.append(chr(int(dec_bits, 2)))
    return ''.join(result_chars)
