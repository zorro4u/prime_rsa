"""
RSA Encrypt/Decrypt Algorithm
---
Tutorial, Testing, Learning
User Input, UTF-8 supported
---
based on John Dewey/2024
https://medium.com/@johndewey02003/rsa-encryption-algorithm-with-implementation-in-python-eed2ab421e81
---
2026, zorro4u
"""
import time
import secrets
from math import gcd

from primzahl import prime_evaluate
from mrt import MRT
from output_helper import Toolbox as tb
from output_helper import Color as c


## ----------------
##
# default values if not user inputs
MESSAGE_DEFAULT = '*** 1€ for all ***'
KEY_DEFAULT     = 1024

KEY_UNTIL = 32            # calculating all primes within a small range
KEY_ABOVE = 32            # search primes via MRT probability
DEFAULT_EXPONENT = 65537  # default public key exponent

RSA_DIC = {
    'p_list'   : [],
    'len_array': [],
    'keysize'  : 0
}


## ----------------
## Calculating Prime
##
def find_prime(bits: int) -> int:
    """find a prime
    """
    return MRT.get_prime(bits)


def primepair_okay(p: int, q: int, total: int) -> bool:
    """check prime pair
    """
    if p == q:
        return False

    found_size = int(p * q).bit_length()
    return total == found_size


def find_two_primes(prime_bits: int) -> tuple[int, int]:
    """find two prime numbers within a range
    """
    key_bits   = prime_bits * 2
    shift_bits = prime_bits // 16
    p_bits = prime_bits + shift_bits
    q_bits = prime_bits - shift_bits

    p = find_prime(p_bits)
    q = find_prime(q_bits)

    # together, they equal the target of key length target
    change_p = False
    while not primepair_okay(p, q, key_bits):
        if change_p:
            p = find_prime(p_bits)
        else:
            q = find_prime(q_bits)

        change_p = not change_p

    return max(p, q), min(p, q)


def get_prime_pair(bits: int) -> tuple[int, int]:
    """calulate prime numbers in a bit range & search for a prime pair
    """
    p_list    = RSA_DIC['p_list']
    len_array = RSA_DIC['len_array']

    start = time.perf_counter()
    key_bits = bits * 2
    p_range  = 2**bits
    print(f"\nPrime Number Calculation: 2^{bits} / [{tb.format_int(p_range)}]")

    # get primes
    if len_array and len_array >= p_range:
        # already calculated
        primes = [p for p in p_list if p <= p_range]
    else:
        # calculate all primes
        p = prime_evaluate(p_range)
        primes = [val for val, prime in enumerate(p) if prime]
        RSA_DIC['p_list']    = primes
        RSA_DIC['len_array'] = len(p)

    end = time.perf_counter()
    duration = tb.change_time_to_string(end - start)
    print(f"founded: {tb.format_int(len(primes))}x in {duration}")

    # choice two primes
    p = secrets.choice(primes)
    q = secrets.choice(primes)

    # together, they equal the target of key length target
    change_p = False
    while not primepair_okay(p, q, key_bits):
        # search new pair
        if change_p:
            p = secrets.choice(primes)
        else:
            q = secrets.choice(primes)

        change_p = not change_p

    return max(p, q), min(p, q)


## ----------------
## Calculating Keys
##
def calc_public_key(phi: int) -> int:
    """
    Public Exponent e

    Default e=65537 can fail on tiny phi.
    Fall back to an other (odd) e
    until it is coprime to phi_n.
    """
    e = DEFAULT_EXPONENT
    while gcd(e, phi) != 1:
        e = 0
        while e < 3:
            e = secrets.randbelow(phi) | 1

    return e


def calc_private_key(e: int, phi: int) -> int:
    """
    Private Exponent d

    The Euler totient function φ(n) = (p - 1)(q - 1) is used
    instead of λ(n) for calculating. Since φ(n) is always
    divisible by λ(n), the algorithm works as well.
    """
    d = pow(e, -1, phi)
    if (e * d) % phi != 1:
        # Determine d as d ≡ e - 1 (mod φ(n)).
        # d must be modular multiplicative inverse of e modulo φ(n).
        raise ValueError('e and d are not multiplicative inverse')
    assert (e * d) % phi == 1, "internal error: inverse not found"

    return d


def calc_private_key_v2(e: int, phi: int) -> int:
    """
    Extended Euclidean algorithm for the modular inverse.

    Returns the d in [0, phi) such that (e * d) % phi == 1.
    Raises ValueError if no inverse exists.
    """
    u0, u1 = 1, 0
    a, b = e, phi
    while b:
        q = a // b
        a, b = b, a - q * b
        u0, u1 = u1, u0 - q * u1
    d = u0 % phi
    if d < 0:
        d += phi

    if (e * d) % phi != 1:
        # Determine d as d ≡ e - 1 (mod φ(n)).
        # d must be modular multiplicative inverse of e modulo φ(n).
        raise ValueError('e and d are not multiplicative inverse')
    assert (e * d) % phi == 1, "internal error: inverse not found"

    return d


## ----------------
## Key Generating Routine
##
def in_calc_range(key_bit: int) -> bool:
    """key range check

    ranges:
      1. calculating all primes within a small range
      2. undefined range
      3. search primes via MRT probability
    """
    return key_bit <= KEY_UNTIL or key_bit >= KEY_ABOVE


def key_normalize(key: int) -> int:
    """ Key Size normalize to 8*2^n
    """
    key = key if key else 1
    base  = 8
    knorm = 0
    n = 0
    while key > knorm:
        knorm = base * 2**n
        n += 1
    return knorm


def generate_rsa_key(n_bits: int) -> tuple:
    """
    Return an RSA key pair generated using primes p and q.

    Preconditions:
        - p and q are prime
        - p != q
    """
    if not in_calc_range(n_bits):
        n_bits = KEY_ABOVE
        print('\nError Finding PrimePair:')
        print(f'The key size was increased to minimum size {KEY_ABOVE}b')

    if n_bits >= 2048:
        print(
            f'Generating RSA {c.GREEN}{n_bits}{c.OFF} bit key. This may take some time...')
    else:
        print(
            f'Generating RSA {c.GREEN}{n_bits}{c.OFF} bit key...'
        )
    start = time.perf_counter()

    while True:
        # two different prime algorithms available
        if n_bits <= KEY_UNTIL:
            # calculate all primes in the range and get two of them
            p, q = get_prime_pair(n_bits // 2)
        else:
            # get two most probable primes
            p, q = find_two_primes(n_bits // 2)

        # Compute the product of p and q
        n = p * q

        # Compute phi(n)
        phi_n = (p - 1) * (q - 1)
        try:
            # Choose e such that gcd(e, phi_n) == 1.
            e = calc_public_key(phi_n)

            # Choose d such that e * d % phi_n = 1.
            # or generate a ValueError to repeat the loop and get new primes
            d = calc_private_key(e, phi_n)
            #d = calc_private_key_v2(e, phi_n)

            break   # e and d okay, leave the 'while'-loop

        except ValueError:
            pass

    end = time.perf_counter()
    duration = tb.change_time_to_string(end - start)
    print(
        f'Key generation completed after {duration}.\n'
    )
    return (n, e), (n, d), (p, q)   # public, private, primes


## ----------------
## Key Usage
##
def encrypt(message: int|str, public_key: tuple[int, int]) -> int:
    """
    Encrypt the given plaintext using the recipient's public key.

    Preconditions:
        - public_key is a valid RSA public key (n, e)
        - 0 <= plaintext < n_key
    """
    msg = message
    n, e = public_key

    # convert message in a numeric utf-8 integer code
    if isinstance(msg, int):
        msg = str(msg)
    m = int.from_bytes(msg.encode('utf-8'))

    return pow(m, e, n)


def decrypt(cypher_code: int, private_key: tuple[int, int]) -> str:
    """
    Decrypt the given ciphertext using the recipient's private key.

    Preconditions:
        - private_key is a valid RSA private key (n, d)
        - 0 < ciphercode < n_key
    """
    c = cypher_code
    n, d = private_key
    m = pow(c, d, n)

    # returns an integer as an utf-8 string
    msg_len = (m.bit_length() + 7) // 8 or 1    # counts byte length
    msg_enc = m.to_bytes(msg_len)               # int -> bytes
    try:
        msg_str = msg_enc.decode('utf-8')

    except UnicodeDecodeError:
        exit('\nKEY_ERROR: message size greater than key size.\n')

    return msg_str


## ----------------
## IN & OUT / User Interaction
##
def user_input() -> tuple[str, int]:
    """User Input
    """
    # Input Message
    txt1 = 'Message to encrypt : '
    msg  = input(txt1)

    # [enter] -> default message
    if len(msg) == 0:
        msg = MESSAGE_DEFAULT
        up  = '\33[1A'
        right = f'\33[{len(txt1)}C'
        print(f'{up}{right}{msg}')   # 1Up, xRight

    # message bit length for n_key minimum
    m_bit = len(msg.encode('utf-8')) * 8        # byte*8

    # Input Key Size
    kstr = f'>{m_bit}'
    txt2 = f"RSA key size {c.GREY}{kstr:>5}{c.OFF} : "
    size = tb.input_int(txt2)
    size = key_normalize(size)    # -> 8*2^n

    # key-size shorter then message, increase key size above
    key_min = m_bit + 1 if m_bit % 2 else m_bit     # even bit size
    key_min += 2                                    # key > message
    key_min = key_normalize(key_min)
    if size < key_min:
        size = key_min if in_calc_range(key_min) else KEY_ABOVE

        # (-9)factor, depending on specific formatting txt2
        right = f'\33[{len(txt2)-9}C'
        up = '\33[1A'
        print(f'{up}{right}{size:<10}')

    if size > 6000:
        quest = f'\nShould start the time-consuming {size}b key generation now? '
        if not tb.input_bool(quest):
            exit()

    print()
    RSA_DIC['keysize'] = size

    return msg, size


def summary_output(out: dict) -> None:
    """Summary Output
    """
    n, e = out['keys'][0]
    _, d = out['keys'][1]
    p, q = out['keys'][2]
    (message,
    encrypted,
    decrypted) = out['msg']

    m_bit = len(message.encode('utf-8')) * 8
    c_bit = int(encrypted).bit_length()

    cut = 30
    p_str = p if len(str(p)) < cut else f'{str(p)[:cut]}...'
    q_str = q if len(str(q)) < cut else f'{str(q)[:cut]}...'
    n_str = n if len(str(n)) < cut else f'{str(n)[:cut]}...'
    d_str = d if len(str(d)) < cut else f'{str(d)[:cut]}...'
    e_str = f'{c.YELLOW}{e}{c.OFF}' if e != DEFAULT_EXPONENT else e
    c_str = encrypted if len(str(encrypted)) < cut else f'{str(encrypted)[:cut]}...'

    print(f"p: [{len(str(p)):>4}d {int(p).bit_length():>4}b] {p_str}")
    print(f"q: [{len(str(q)):>4}d {int(q).bit_length():>4}b] {q_str}")
    print(f"n: [{len(str(n)):>4}d {c.GREEN}{int(n).bit_length():>4}{c.OFF}b] {n_str}")
    print(f"d: [{len(str(d)):>4}d {int(d).bit_length():>4}b] {d_str}")
    print(f"e: [{len(str(e)):>4}d {int(e).bit_length():>4}b] {e_str}\n")

    print(f"Original message: [{len(str(message))}c {m_bit}b] \n{c.BLUE}{message}{c.OFF}\n")
    print(f"ENCRYPTED MESSAGE (c=m^e mod n): [{len(str(encrypted))}d {c_bit}b] \n{c_str}\n")
    print(f"DECRYPTED MESSAGE (m=c^d mod n): \n{c.BLUE}{decrypted}{c.OFF}")

    if str(decrypted) == message:
        print("\nRound-trip OK: \nencrypt then decrypt returns the original message.")
    else:
        print(f"\nRound-trip {c.RED}failed{c.OFF}")



## ----------------
## RSA Main Routine
##
def rsa():
    """RSA encrypt/decrypt test algoritm
    """
    message  = MESSAGE_DEFAULT
    key_size = KEY_DEFAULT

    # set the values
    message, key_size = user_input()

    # generates the keys
    public, private, primes = generate_rsa_key(key_size)

    # Sender encrypts plaintext message
    encrypted = encrypt(message, public)

    # Receiver decrypts the cipher message
    decrypted = decrypt(encrypted, private)

    # show the result
    out = {
        'keys': (public, private, primes),
        'msg' : (message, encrypted, decrypted)
    }
    summary_output(out)


## ----------------
## Program Start
##
if __name__ == "__main__":

    looping = True
    while looping:
        rsa()
        looping = tb.looping_question()


# EOF
