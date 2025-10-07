def P_10(key: str) -> str:
    """
    Permute the key using P10 permutation.

    Args:
        key (str): The 10-bit key.

    Returns:
        str: The permuted 10-bit key.
    """
    p10 = [3, 5, 2, 7, 4, 10, 1, 9, 8, 6]
    return ''.join(key[i-1] for i in p10)

def P_8(key: str) -> str:
    """
    Permute the key using P8 permutation.

    Args:
        key (str): The 10-bit key.

    Returns:
        str: The permuted 8-bit key.
    """
    p8 = [6, 3, 7, 4, 8, 5, 10, 9]
    return ''.join(key[i-1] for i in p8)

def LeftShift_1(key: str) -> str:
    """
    Left shift the key.

    Args:
        key (str): The 5-bit key.

    Returns:
        str: The left-shifted 5-bit key.
    """
    LS_1 = [2, 3, 4, 5, 1]
    return ''.join(key[i-1] for i in LS_1)

def LeftShift_2(key: str) -> str:
    """
    Left shift the key.

    Args:
        key (str): The 5-bit key.

    Returns:
        str: The left-shifted 5-bit key.
    """
    LS_2 = [3, 4, 5, 1, 2]
    return ''.join(key[i-1] for i in LS_2)

def IP(key: str) -> str:
    """
    Permute the key using IP permutation.

    Args:
        key (str): The 8-bit key.

    Returns:
        str: The permuted 8-bit key.
    """
    ip = [2, 6, 3, 1, 4, 8, 5, 7]
    return ''.join(key[i-1] for i in ip)

def IP_inverse(key: str) -> str:
    """
    Permute the key using IP^-1 permutation.

    Args:
        key (str): The 8-bit key.

    Returns:
        str: The permuted 8-bit key.
    """
    ip_inverse = [4, 1, 3, 5, 7, 2, 8, 6]
    return ''.join(key[i-1] for i in ip_inverse)

def EPBox(key: str) -> str:
    """
    Permute the key using EPBox permutation.

    Args:
        key (str): The 4-bit key.

    Returns:
        str: The permuted 8-bit key.
    """
    epbox = [4, 1, 2, 3, 2, 3, 4, 1]
    return ''.join(key[i-1] for i in epbox)

def SBox_1(key: str) -> str:
    """
    Permute the key using SBox-1 permutation.

    Args:
        key (str): The 4-bit key.

    Returns:
        str: The permuted 4-bit key.
    """
    sbox_1 = [
        ['01', '00', '11', '10'],
        ['11', '10', '01', '00'],
        ['00', '10', '01', '11'],
        ['11', '01', '00', '10']
    ]
    row = int(key[0] + key[3], 2)
    col = int(key[1] + key[2], 2)
    return sbox_1[row][col]

def SBox_2(key: str) -> str:
    """
    Permute the key using SBox-2 permutation.

    Args:
        key (str): The 4-bit key.

    Returns:
        str: The permuted 4-bit key.
    """
    sbox_2 = [
        ['00', '01', '10', '11'],
        ['10', '11', '01', '00'],
        ['11', '00', '01', '10'],
        ['10', '01', '00', '11']
    ]
    row = int(key[0] + key[3], 2)
    col = int(key[1] + key[2], 2)
    return sbox_2[row][col]

def SPBox(key: str) -> str:
    """
    Permute the key using SPBox permutation.

    Args:
        key (str): The 4-bit key.

    Returns:
        str: The permuted 4-bit key.
    """
    spbox = [2, 4, 3, 1]
    return ''.join(key[i-1] for i in spbox)

def XOR(a: str, b: str) -> str:
    """
    Bitwise XOR for two equal-length binary strings (consisting of '0' and '1').

    Args:
        a (str): Binary string.
        b (str): Binary string.

    Returns:
        str: Resulting binary string of the same length.

    Raises:
        ValueError: If inputs are not equal length or contain non-binary characters.
    """
    if len(a) != len(b):
        raise ValueError("XOR requires equal-length strings")
    if set(a) - {'0', '1'} or set(b) - {'0', '1'}:
        raise ValueError("XOR inputs must be binary strings containing only '0' or '1'")
    return ''.join('0' if x == y else '1' for x, y in zip(a, b))