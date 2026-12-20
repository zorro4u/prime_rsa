"""
Miller-Rabin-Test

- get a odd prime number
- check if a number is prime

with a deterministic variant for small number candidates
with comments
"""
import secrets


## ----------------
##
class MRT:
    """Miller-Rabin-Test and all Co-Functions
    """

    @staticmethod
    def get_prime(max_bit_size: int) -> int:
        """get a prime
        """
        while True:
            prime_number = MRT.random_odd_int(max_bit_size)
            #print(prime_number)

            if MRT.is_prime(prime_number):
                return prime_number


    @staticmethod
    def is_prime(candidate: int) -> bool:
        """returns if prime

        some simple pre tests before
        initializing & starting the Miller-Rabin-Test
        """
        n = candidate

        # a simple sieve cascade
        if n in MRT.LOWPRIMES:  # knowned primes
            return True
        if n <= MRT.LOWPRIMES[-1]:
            return False
        if MRT.check2div(n):
            return False
        if MRT.check3div(n):
            return False
        if MRT.check5div(n):    # divisible by 5
            return False
        # multiples of knowned primes / (2,3,5) done
        for prime in MRT.LOWPRIMES[3:]:
            if n % prime == 0:
                return False

        # Set the factor 'k' to repeating the MRT
        # 40, the probability of a false is 2^-80
        k = 40
        '''
        bits = n.bit_length()
        if bits >= 1500:
            k = 3
        elif bits >= 1024:
            k = 4
        elif bits >= 512:
            k = 7
        '''

        return MRT.miller_rabin_test(n, k)


    @staticmethod
    def miller_rabin_test(n: int, k: int=40) -> bool:
        """check if n probably prime

        'n' is a prime number candidate and 'k' is the number of base to try
        (default to 40 where probability of a false is 2^-80)

        Returns true if n is a (probable) prime
        Returns false if n is a composite number

        a^d, a^2d, a^4d, a^(2^j*d)
        Ist n eine Primzahl, dann gilt nach dem kleinen Fermatschen Satz
        a^(2^j*d) = a^(n−1) ≡ 1 (mod n)
        und obige Folge hat deshalb 1 als letztes Element.
        """
        # a simple sieve
        if n in (2, 3):
            return True
        if n < 5:
            return False
        if not n & 1:
            return False    # even (0) (bitwise AND)

        # Set odd d to n-1 as d = (n-1)/(2^r).
        # Then keep dividing n-1 by 2^r,
        # incrementing r until d is no longer divisible by 2
        d = n - 1
        r = 0
        while not d & 1:    # even (d % 2 == 0)
            d >>= 1         # the bits shifted to the right by 1. (= d // 2^1)
            r += 1

        # test that n-1 = 2**r * d
        assert n-1 == 2**r * d

        # check if deterministic a-base factors available
        alist = MRT.a_factor(n)
        if alist:
            k = len(alist)

        for i in range(k):
            # Choose a integer base, 'a' to test with
            if alist:
                # deterministic a-factors for small numbers
                a = alist[i]
            else:
                # Choose a random integer
                # Ensures 2 <= a <= n-2
                #random.randint(2, n-2)     # incl. n-2
                #random.randrange(2, n-1)   # excl. n-1
                #secrets.randbelow(n-3) + 2 # excl. n-3, 0..n-4->2..n-2
                a = MRT.randint(n-3) + 2    # excl. n-3, 0..n-4->2..n-2

            # compute the odd power modulo n
            x = pow(a, d, n)       # a^d mod n, a**d % n

            if x in (1, n - 1):
                continue    # next 'i'

            # start squaring until hit the (n-1)st power
            for j in range(1, r):
                # square the current power
                x = pow(x, 2, n)

                # let x = a^{2^(j-1) * r}, then note that y = x^2 (mod n)
                # so, we have x^2 = 1 (mod n)
                # but we know that x != 1 or -1 (mod n)
                # whence we get that n is composite.
                if x == 1:
                    return False

                # now, y is a^{2^j * r} mod n
                if x == n - 1:
                    a = 0
                    break   # exit 'for'-loop

            # a is a strong witness (to compositeness) for n
            if a:
                return False

        return True


    ## ----------------
    ##
    LOWPRIMES = (
        2, 3, 5, 7,
        11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
        101, 103, 107, 109, 113, 127, 131, 137, 139, 149,
        151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 199,
        211, 223, 227, 229, 233, 239, 241, 251, 257, 263, 269, 271, 277, 281, 283, 293,
        307, 311, 313, 317, 331, 337, 347, 349, 353, 359, 367, 373, 379, 383, 389, 397,
        401, 409, 419, 421, 431, 433, 439, 443, 449, 457, 461, 463, 467, 479, 487, 491, 499,
        503, 509, 521, 523, 541, 547, 557, 563, 569, 571, 577, 587, 593, 599,
        601, 607, 613, 617, 619, 631, 641, 643, 647, 653, 659, 661, 673, 677, 683, 691,
        701, 709, 719, 727, 733, 739, 743, 751, 757, 761, 769, 773, 787, 797,
        809, 811, 821, 823, 827, 829, 839, 853, 857, 859, 863, 877, 881, 883, 887,
        907, 911, 919, 929, 937, 941, 947, 953, 967, 971, 977, 983, 991, 997
        )


    @staticmethod
    def a_factor(n: int) -> tuple:
        """a-base factors for a deterministic variant for small numbers

        https://en.wikipedia.org/wiki/Miller%E2%80%93Rabin_primality_test
        """
        a = {
        2_047: (2,),            # 2^11
        1_373_653: (2, 3),      # 2^21
        9_080_191: (31, 73),    # 2^24
        25_326_001: (2, 3, 5),  # 2^25
        1_050_535_501: (336781006125, 9639812373923155),        # 2^30
        3_215_031_751: (2, 3, 5, 7),                            # 2^32
        4_759_123_141: (2, 7, 61),                              # 2^33
        1_122_004_669_633: (2, 13, 23, 1662803),                # 2^41
        2_152_302_898_747: (2, 3, 5, 7, 11),                    # 2^41
        3_474_749_660_383: (2, 3, 5, 7, 11, 13),                # 2^42
        341_550_071_728_321:
            (2, 3, 5, 7, 11, 13, 17),                           # 2^49
        3_825_123_056_546_413_051:
            (2, 3, 5, 7, 11, 13, 17, 19, 23),                   # 2^62
        318_665_857_834_031_151_167_461:
            (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37),       # 2^79
        3_317_044_064_679_887_385_961_981:
            (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41),   # 2^82
        1_543_267_864_443_420_616_877_677_640_751_301:          # 2^111 (18 primes)
            (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61),
        }
        a_keys = sorted(a.keys())
        a_list = [a[k] for k in reversed(a_keys) if n < k]
        return tuple(a_list[-1]) if a_list else ()


    @staticmethod
    def check2div(value: int) -> bool:
        """check the last digit and get the divisibility by 2
        """
        return int(str(abs(value))[-1]) % 2 == 0


    @staticmethod
    def check3div(value: int) -> bool:
        """Calculate the checksum and check to divisible by 3
        """
        return sum(int(digit) for digit in str(abs(value))) % 3 == 0


    @staticmethod
    def check5div(value: int) -> bool:
        """check the last digit and get the divisibility by 5
        """
        return int(str(abs(value))[-1]) in (0, 5)


    @staticmethod
    def random_odd_int(bit_size: int) -> int:
        """random odd integer for prime calculating
        """
        val = MRT.random_int(bit_size)
        # val = val + 1 if val % 2 == 0 else val
        return val | 1    # bitwise OR -> odd


    @staticmethod
    def randint(max_val: int) -> int:
        """random integer for MRT
        """
        bit_size = max_val.bit_length()

        tried = 0
        while True:
            val = MRT.random_int(bit_size)
            if val <= max_val:
                break

            if tried % 10 == 0 and tried:
                bit_size -= 1

            tried += 1

        return val


    @staticmethod
    def random_int(bits: int) -> int:
        """random integer, bit ranged
        """
        # 8bit (256) range minimum
        #bits = 8 if bits < 8 else bits
        #return secrets.randbits(bits)
        return secrets.SystemRandom().randrange(2, 2**bits)



## ----------------
##
if __name__ == "__main__":

    test = MRT.get_prime(64)    # 2^64
    print(MRT.is_prime(test), test)


# EOF
