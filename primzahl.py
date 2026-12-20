"""
Primzahlen finden
Primzahlfaktoren einer Zahl finden
---
mit einfacher Sieb-Methode
---
kleine Sammlung zur Webrecherche,
Code inspiriert durch github.com/pittermann
---
2026 zorro4u
"""
import time
import math
import functools as ft
from itertools import chain

from output_helper import Toolbox as tb

# ----------- #

# Modulauswahl
find_primefactors = True      # Modul Primzahlfaktoren-Suche
find_prime = True             # Modul Primzahlen-Suche
find_prime_in_prime = False   # Modul Primzahlen-Suche, die nur Primzahlen enthalten

# Eingabewert (je nach Modulauswahl)
VALUE_TO_FACTORIZE = 24122026 # zu faktorisierender Wert
MAX_PRIME          = 24122026 # Höchstwert der Primzahlensuche (10**9 (30bit) -> 2min15)

# Anzeigeoptionen
SHOW_PRIMES = True  # zeige jede gefundene Primzahl
BLOCKSIZE = 10      # Zeilenlänge
SPACER    = '|'     # Trennzeichen
CUT_LOW   = 0       # Beginn Bildschirmausgabe, Anfangszahl
CUT_HIGH  = 0       # Ende Bildschirmausgabe, Endzahl (0: deaktiviert)
MAX_VIEW  = 10**4   # maximaler Anzeigebereich

# Berechnungsvariablen
PRIMES    = []   # bool. Array
DURATION  = 0.0  # Berechnungsdauer (sec)


if find_primefactors:
    find_prime = False
    find_prime_in_prime = False

elif find_prime_in_prime:
    find_prime = False
    find_primefactors = False

elif find_prime:
    find_prime_in_prime = False
    find_primefactors = False

# default
else:
    find_prime  = True


# ----------- #

def prime_evaluate(max_value: int) -> list[bool]:
    """
    Jede Zahl zwischen 1 und max_value wird zuerst als Primzahl angenommen
    und der Wert mit True vorbelegt. Da prime[0] die 0 und prime[1] die 1 repräsentiert
    und somit per se keine Primzahlen sind, werden die mit False vorbelegt.
    Einfache Sieb-Methode:
    alle Vielfachen einer Zahl ausschliessen, d.h.
    nur 2 und alle ungerade Zahlen
    nur bis Wurzel von Endzahl, danach alles nur Vielfache
    """
    global DURATION, PRIMES

    if max_value < 2:
        return [False]

    starttime = time.time()
    primes    = [True] * (max_value+1)    # bool. Array => True
    primes[0] = False
    primes[1] = False
    max_sqrt  = int(math.floor(max_value**0.5) + 1)

    # Schleife ab 2 und dann über ungerade Zahlen bis zur Wurzel des Endwertes
    # [2,3,5,7,..]
    for i in chain([2], range(3, max_sqrt, 2)):
        if primes[i]:
            # Streiche alle Vielfachen von i
            # teilweise mehrfach: 2*5, 5*2 = 10
            for k in range(i*i, max_value+1, i):
                primes[k] = False

    endtime  = time.time()
    DURATION = endtime - starttime
    PRIMES   = primes

    # Liste mit Primzahlen
    #p = [value for value, prime in enumerate(primes) if prime]

    return primes   # bool Array über alle Zahlen


def prime_in_prime(max_value: int) -> list[bool]:
    """
    aus einem Prime-Array diejenigen Zahlen finden,
    deren Ziffern ebenso Primzahlen sind.
    """
    if max_value < 2:
        return [False]

    # einstellige Primzahlen
    low = prime_evaluate(10)
    lowprime = []    # incl. [1]
    lowprime += [val for val, prime in enumerate(low) if prime]

    # alle möglichen Primzahlen bis zur Obergrenze ermitteln
    primes = prime_evaluate(max_value)

    noprime = False
    for p, primetrue in enumerate(primes):
        if primetrue:
            for digit in str(abs(p)):
                if int(digit) not in lowprime:
                    noprime = True
            if noprime:
                primes[p] = False
                noprime   = False

    # Liste mit Primzahlen
    #p = [value for value, prime in enumerate(primes) if prime]

    return primes


def prime_factoring(value_to_check: int) -> list:
    """
    Liste von Primfaktoren einer Zahl (>1)
    mit einfacher Sieb-Methode
    """
    if value_to_check < 2:
        return []

    if value_to_check >= 10**9:
        print('calculating...\n')

    starttime = time.time()
    value = value_to_check
    pf = []   # Liste der Primfaktoren

    # Wurzel der Zahl
    max_sqrt = int(math.floor(value**0.5) + 1)

    # alle möglichen Primzahlen ermitteln
    p_array = prime_evaluate(value//2)

    # bool. Array aller Zahlen in Liste mit Primzahlen wandeln (bis zur Wurzel)
    primes = [val for val, prime in enumerate(p_array) if prime and val <= max_sqrt]

    # auf Teilbarkeit testen
    # 2-teilbar: letzte Ziffer gerade
    # 3-teilbar: Quersumme durch 3 teilbar
    # 5-teilbar: letzte Ziffer 0 oder 5
    # 7-teilbar: ...
    # --> Div m. Rest, Modulo % , == 0 : kein Rest => teilbar

    # auf Teilbarkeit durch 2 und alle ungeraden Zahlen
    #for i in chain([2], range(3, max_sqrt, 2)):

    # auf Teilbarkeit durch alle Primzahlen testen,
    # bis zur Wurzel der untersuchten Zahl
    # (darüber hinaus nur jeweiliges Vielfache)
    for p in primes:

        # wenn Wert teilbar, Teiler als Prime speichern
        # und mit neuem Quotienten wiederholen,
        # mehrfaches Vorkommen möglich
        while value % p == 0:
            pf.append(p)
            value //= p   # ganzzahlige Division -> n=int(n/i)

        # Abbruch, wenn alle Teiler gefunden
        # und nicht weiter geteilt werden kann
        if value == 1:
            break

    # wenn Wert nicht weiter geteilt werden konnte,
    # ist Wert selber Prime
    if value > 1:
        pf.append(value)

    endtime  = time.time()
    duration = tb.change_time_to_string(endtime - starttime)
    print(tb.format_int(value_to_check,'_'), ':', duration)
    print(value_to_check==multiplying_items(pf), pf)

    return pf   # Liste der Primfaktoren


def multiplying_items(array: list) -> int:
    """multipliziert alle Listenelemente
    """
    value = 1
    for p in array:
        value *= p
    return value


def gcd(a, b):
    """Return the greatest common divisor using Euclid's Algorithm.
    """
    while b:
        a, b = b, a % b
    return a

def lcm(a, b):
    """Return lowest common multiple.
    """
    return a * b // gcd(a, b)

def lcmm(*args):
    """turn lcm of args.
    """
    return ft.reduce(lcm, args)

# Beispiel:
# Ergebnis: 9828
#print(lcmm(6, 13, 27, 84))


def checksum(value) -> int:
    """Quersumme
    """
    return sum(int(digit) for digit in str(abs(value)))


# ----------- #

def output_primes(primes: list) -> None:
    """Ausgabe aller gefundenen Primzahlen
    """
    # 'primes' - bool. Array über gesamten Bereich

    show_primes = SHOW_PRIMES   # Primzahl anzeigen
    blocksize  = BLOCKSIZE      # Zeilenlänge
    spacer     = SPACER         # Trennzeichen
    cut_low    = CUT_LOW        # Beginn Bildschirmausgabe
    cut_high   = CUT_HIGH       # Ende Bildschirmausgabe
    max_view   = MAX_VIEW       # maximale Ausgabemenge begrenzen
    ct_items   = 0              # Zähler für Primzahlen
    ct_lines   = 1              # Zähler für Zeilen
    max_value  = len(primes)            # Endwert der Primzahlen-Suche
    max_digits = len(str(max_value))    # Anzahl der Stellen der grössten anzuzeigenden Zahl
    sw1 = False
    sw2 = False

    if not show_primes:
        return

    # obere Ausgabegrenze wurde deaktiviert
    if cut_high <= cut_low:
        cut_high = max_value

    # untere Grenze ggf. anpassen
    if cut_low <= 2:
        cut_low = 0
    elif cut_low > max_value:
        cut_low = max_value

    # maximale Ausgabemenge begrenzen
    if ((cut_high - cut_low) > max_view) or (cut_high > max_value):
        if cut_low + max_view <= max_value:
            cut_high = cut_low + max_view
        else:
            cut_high = max_value

    print()
    for p, primetrue in enumerate(primes):
        if primetrue:
            # untere Begrenzung
            if p < cut_low and not sw1:
                print('-- cut --')
                sw1 = True

            # Ausgabebereich
            if (p >= cut_low) and (p <= cut_high):
                print(f"{tb.space_filler(p, max_digits)}{p}{spacer}", end='')
                ct_items += 1

                # Zeilenumbruch nach x Ausgaben
                if (ct_items >= blocksize) and ((ct_items % blocksize) == 0):
                    print()
                    ct_lines += 1

                # extra Leerzeile
                if ct_lines > 10:
                    print()
                    ct_lines = 1

            # oberer Begrenzung
            if p > cut_high and not sw2:
                print('\n-- cut --')
                sw2 = True

    if ct_lines > 1:
        print()
    print()


def output_summary() -> None:
    """Ausgabe der Ergebnisse
    """
    temp  = [True for _, prime in enumerate(PRIMES) if prime]
    ct_primes = len(temp)     # Anzahl gefundener Primzahlen
    max_value = len(PRIMES)-1 # Endwert der Primzahlen-Suche
    duration  = DURATION      # Dauer der Primzahlen-Suche (sec)
    quote = float(ct_primes) / float(max_value)

    print(f"Liste der Zahlen bis:  {tb.format_int(max_value,'_')}")
    print(f"Gefundene Primzahlen:  {tb.format_int((ct_primes),'_')}")
    if quote > 0.01:
        print(f"Quote zur Gesamtzahl:  {quote:.2f} %")
    if duration > 0.01:
        print(f"Dauer der Berechnung:  {tb.change_time_to_string(duration)}")


# ----------- #

def main():
    """Start
    """
    primes = []

    if find_prime:
        primes = prime_evaluate(MAX_PRIME)

    if find_prime_in_prime:
        primes = prime_in_prime(MAX_PRIME)

    if find_primefactors:
        pf_list = prime_factoring(VALUE_TO_FACTORIZE)

    # Array mit den Zahlen
    #primes = [val for val, prime in enumerate(primes) if prime]
    #print(len(primes), primes)

    if not primes:
        primes = PRIMES

    output_primes(primes)

    # Endausgabe der Ergebnisse
    output_summary()


# ----------- #

if __name__ == '__main__':
    main()
    input()


# EOF
