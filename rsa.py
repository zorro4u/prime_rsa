"""
RSA Encrypt/Decrypt Algorithm
---
Tutorial, Testing, Learning
User Input
---
based on John Dewey/2024
https://medium.com/@johndewey02003/rsa-encryption-algorithm-with-implementation-in-python-eed2ab421e81
---
2026 zorro4u
"""
import time
import secrets
from math import gcd

from primzahl import prime_evaluate
from output_helper import Toolbox as tb
from output_helper import Color as c


## ----------------
##
# default values if not user inputs
MESSAGE_DEFAULT = 'Knalltütenkasper'
KEY_DEFAULT     = 1024

# 54/11sec, 56/30s, 58/56sec, 60/4m ... 4096/15sec
KEY_UNTIL = 60            # calculating all primes within a small range
KEY_ABOVE = 256           # search primes via MRT probability
DEFAULT_EXPONENT = 65537  # default public key exponent

RSA_DIC = {
    'p_list'   : [],
    'len_array': [],
    'keysize'  : 0
}


## ----------------
## Calculating Prime
##
def random_int_v0(bits: int) -> int:
    """random integer, bit ranged
    """
    bits = bits if bits >= 8 else 8
    #random_bytes = os.urandom(bits//8)
    random_bytes = secrets.token_bytes(bits//8)
    return int.from_bytes(random_bytes, 'big', signed=False)


def random_int(bits: int) -> int:
    """random integer, bit ranged
    """
    bits = bits if bits >= 8 else 8
    return secrets.randbits(bits)
    #return secrets.SystemRandom().randrange(2**bits)


def random_odd_int(bits: int) -> int:
    """random odd integer for prime calculating
    """
    val = random_int(bits)
    # val = val + 1 if val % 2 == 0 else val
    return val | 1    # bitwise OR


def randint(max_val: int) -> int:
    """random integer for MRT
    """
    bit_size = int(max_val).bit_length()

    tried = 0
    while True:
        val = random_int(bit_size)
        if val <= max_val:
            break

        if tried % 10 == 0 and tried:
            bit_size -= 1

        tried += 1

    return val


def miller_rabin_test(n: int, k: int) -> bool:
    """check if n probably prime
    """
    low = (2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97)
    if n in low:
        return True

    # returns if even (0) (bitwise AND)
    if not n & 1:
        return False

    d = n - 1
    r = 0

    while not d & 1:
        r += 1
        d >>= 1     # the bits shifted to the right by 1. (= d // 2^1)

    for _ in range(k):
        a = randint(n - 3) + 1
        x = pow(a, d, n)

        if x == 1 or x == n - 1:
            continue

        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == 1:
                return False
            if x == n - 1:
                break
        else:
            return False

    return True


def find_prime(bits: int) -> int:
    """find a prime
    """
    # 8bit (256) range minimum
    bits = bits if bits >= 8 else 8
    bit_size = 0

    if bits >= 1500:
        bit_size = 3
    elif bits >= 1024:
        bit_size = 4
    elif bits >= 512:
        bit_size = 7

    while True:
        prime_number = random_odd_int(bits)

        if miller_rabin_test(prime_number, bit_size + 1):
            return prime_number


def is_acceptable(p: int, q: int, total: int) -> bool:
    """check prime pair
    """
    # n_key < 256: no prime pair founded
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
    while not is_acceptable(p, q, key_bits):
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
    while not is_acceptable(p, q, key_bits):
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
    return key_bit < KEY_UNTIL or key_bit >= KEY_ABOVE


def generate_rsa_key(n_bits: int):
    """
    Return an RSA key pair generated using primes p and q.

    The return value is a tuple containing two tuples:
      1. The first tuple is the private key, containing (p, q, d).
      2. The second tuple is the public key, containing (n, e).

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
        if n_bits < KEY_UNTIL:
            p, q = get_prime_pair(n_bits // 2)
        else:
            p, q = find_two_primes(n_bits // 2)

        # Compute the product of p and q
        n = p * q

        # Compute phi(n)
        phi_n = (p - 1) * (q - 1)
        try:
            # Choose e such that gcd(e, phi_n) == 1.
            e = calc_public_key(phi_n)

            # Choose d such that e * d % phi_n = 1.
            #d = calc_private_key(e, phi_n)
            d = calc_private_key_v2(e, phi_n)

            break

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
        - 0 < plaintext < n_key
    """
    msg = message
    n, e = public_key

    # convert message in numeric ascii-code
    if isinstance(msg, int):
        msg = str(msg)
    m = tb.ascii_string_to_integer(msg)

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

    return tb.integer_to_ascii(m)


## ----------------
## IN & OUT / User Interaction
##
def user_input() -> tuple[str, int]:
    """User Input
    """
    # Input Message
    txt1 = 'Message to encrypt: '
    msg  = input(txt1)

    # [enter] -> default message
    if len(msg) == 0:
        msg = MESSAGE_DEFAULT
        up  = '\33[1A'
        right = f'\33[{len(txt1)}C'
        print(f'{up}{right}{msg}')   # 1Up, xRight

    # message bit length for n_key minimum
    k = tb.ascii_string_to_integer(msg).bit_length() + 2
    key_min = k + 1 if k % 2 else k     # even bits

    # Input Key Size
    default = key_min if key_min else KEY_DEFAULT
    kstr = f'({default})'
    txt2 = f"RSA key size {c.GREY}{kstr:>5}{c.OFF}: "
    size = tb.input_int(txt2)

    # n_key-size shorter then message, increase key size
    if size < default:
        enter = not size
        size = default if in_calc_range(default) else KEY_ABOVE
        # (-9)factor, depending on specific formatting txt2
        right = f'\33[{len(txt2)-9}C'
        up = '\33[1A'
        print(f'{up}{right}{size:<10}')
        if not enter:
            print('The key size was set to larger the message size.')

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

    m_bit = tb.ascii_string_to_integer(message).bit_length()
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

    print(f"Original message: [{len(str(message))}d {m_bit}b] \n{c.BLUE}{message}{c.OFF}\n")
    print(f"ENCRYPTED MESSAGE (c=m^e mod n): [{len(str(encrypted))}d {c_bit}b] \n{c_str}\n")
    print(f"DECRYPTED MESSAGE (m=c^d mod n): \n{c.BLUE}{decrypted}{c.OFF}")

    if str(decrypted) == message:
        print("\nRound-trip OK: \nencrypt then decrypt returns the original message.")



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
