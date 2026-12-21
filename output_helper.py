""" Sammlung verschiedener Hilfsfunktionen zur formatierten Ausgabe
"""
from itertools import cycle
import string


# ANSI escape code:
# \33[4C jump 4x right (= " "*4)
# \33[1A jump 1x up
# A B C D : up, down, right, left


class Color:
    """ ANSI escape foreground color (30-37)/90-97
    """
    DARKCYAN = '\033[36m'
    GREY     = "\033[90m"
    RED      = '\033[91m'
    GREEN    = '\033[92m'
    YELLOW   = '\033[93m'
    BLUE     = '\033[94m'
    PURPLE   = '\033[95m'
    CYAN     = '\033[96m'
    WHITE    = "\033[97m"

    GREENBOLD  = '\033[92m\033[1m'
    BLUEBOLD   = '\033[94m\033[1m'
    PURPLEBOLD = '\033[95m\033[1m'
    CYANBOLD   = '\033[96m\033[1m'
    YELLBOLD   = '\033[1m\033[93m'
    REDBOLD    = '\033[1m\033[91m'

    BOLD      = '\033[1m'
    ITALIC    = '\033[3m'
    UNDERLINE = '\033[4m'
    OFF = '\033[0m'


class Toolbox:
    """ Sammlung von Funktionen
    """

    @staticmethod
    def change_time_to_string(sec_to_convert: float) -> str:
        """
        TimeConverter
        0.321456 -> '321 msec'
        5.321456 -> '5.32 sec'
        45.32145 -> '45.3 sec'
        105.3214 -> '1m 41s'
        216105.3 -> '2d 12h 1m'
        (nano_sec set to 0)
        """
        time_list = []
        time_str = ""
        day = hour = minute = second = 0

        if sec_to_convert < 10**-6:   # nano, nsec
            nsec = 0
            time_list = [nsec, " nsec"]
        elif sec_to_convert < 10**-3: # micro, µsec
            usec = int(round(sec_to_convert*10**6, 0))
            msec = f'{usec/1000:.2f}'
            time_list = [msec, " msec"]
        elif sec_to_convert < 1:      # milli, msec
            msec = int(round(sec_to_convert*10**3, 0))
            time_list = [msec, " msec"]
        else:
            # seconds, comma formated
            if sec_to_convert < 10:
                second = round(sec_to_convert, 2)
            elif sec_to_convert < 60:
                second = round(sec_to_convert, 1)
            else:
                second = int(round(sec_to_convert))

            time_list = [second, " sec"]

        # splitted output above one minute
        if second >= 60:
            minute, second = divmod(second, 60)
            time_list = [minute, "m ", second, "s"]

        if minute >= 60:
            hour, minute = divmod(minute, 60)
            time_list = [hour, "h ", minute, "m"]

        if hour >= 24:
            day, hour = divmod(hour, 24)
            time_list = [day, "d ", hour, "h ", minute, "m"]

        # list to string
        for i in time_list:
            time_str += str(i)

        return time_str


    @staticmethod
    def space_filler(a, b) -> str:
        """führende Leerstellen statt Nullen wie bei zfill(x) ausgeben
        """
        space = ''
        for _ in range(len(str(a)), b):
            space += ' '
        return space


    @staticmethod
    def format_int(i: int, sep='.') -> str:
        """Integer mit Tausender-Trennzeichen ausgeben
        """
        cyc = cycle(['', '', sep])
        s = str(i)
        last = len(s) - 1
        formatted = [(next(cyc) if idx != last else '') + char
            for idx, char in enumerate(reversed(s))]
        return ''.join(reversed(formatted))


    @staticmethod
    def ascii_string_to_integer(message: str) -> int:
        """ASCII-Zeichen zu Zahlenfolge wandeln
        """
        numbers = ''
        for letter in message:
            numbers += str(ord(letter))
        return int(numbers)


    @staticmethod
    def integer_to_ascii(number: int) -> str:
        """Zahlenfolge in ASCII-Zeichen wandeln
        """
        space = " "
        german = "üöäÜÖÄß"
        punc_rest = "°§²³´€µ"
        alphabets = (string.digits +
                     string.ascii_letters +
                     string.punctuation + punc_rest +
                     german + space)
        alpha_dic = {ord(char):char for char in alphabets}

        str_number = str(number)
        text = ''
        i = 0
        ct1 = 1
        ct2 = 0

        # Zahlenfolge in Zweier-Abschnitte nach ASCII-Zeichen durchsuchen
        # ggf auf Dreier-Abschnitt erweitern
        while i < len(str_number) + 1:
            if ct1 % 3 == 0:
                # 2-stellig
                dig = int(str_number[ct2:i])
                if dig in alpha_dic:
                    text += alpha_dic[dig]
                else:
                    # 3-stellig
                    dig = int(str_number[ct2:i+1])
                    if dig in alpha_dic:
                        text += alpha_dic[dig]
                        i += 1
                    else:
                        # nicht im Zeichensatz gefunden, Zweierfolge speichern
                        text += '_' + str_number[ct2:i] + '_'
                ct1 += 1
                ct2 = i
            i += 1
            ct1 += 1

        #if text.isdigit():
        #    return int(text)

        return text


    @staticmethod
    def input_bool(text: str) -> bool:
        """ returns a boolean as input value
        """
        while True:
            try:
                x = input(text)

                if x != "":

                    # input as letter -> digit
                    y = ["y", "yes"] + ["j", "ja", "1"]
                    n = ["n", "no", "2"] + ["n", "nein", "0"]
                    if x.lower() in y:
                        x = True
                    elif x.lower() in n:
                        x = False
                    else:
                        x = int("error")  # Exception ValueError

                    return bool(x)

                return True     # [enter]

            except ValueError:
                print("Eingabe: 0/1/n/j")


    @staticmethod
    def input_int(text: str) -> int:
        """ returns an integer as input value
        """
        while True:
            try:
                x = input(text)
                if x != "":
                    x = int(x)
                else:
                    x = 0   # [enter]

                return x

            except ValueError:
                print('nur Ziffern')


    @staticmethod
    def looping_question() -> bool:
        """repeating the loop
        """
        msg_input = '\nRepeat? '
        answ = Toolbox.input_bool(msg_input)
        if answ:
            print('\n' + '-'*40, end='')
        print()
        return answ


    @staticmethod
    def utf_round(msg: str) -> None:
        """utf encode decode round
        """
        msg_enc = msg.encode('utf-8')
        msg_l0  = len(msg_enc) or 1         # byte
        msg_l1  = len(msg_enc) * 8 or 8     # bit
        msg_int = int.from_bytes(msg_enc)
        msg_l2  = msg_int.bit_length()      # bit
        msg_l3  = (msg_int.bit_length() + 7) // 8 * 8 or 8  # bit
        msg_l4  = (msg_int.bit_length() + 7) // 8 or 1      # byte
        msg_enc = msg_int.to_bytes(msg_l4)
        msg_dec = msg_enc.decode('utf-8')
        print('msg \t', msg)
        print('msg_enc ', msg_enc)
        print('msg_l0 \t', msg_l0)
        print('msg_l1 \t', msg_l1)
        print('msg_int ' , msg_int)
        print('msg_l2 \t', msg_l2)
        print('msg_l3 \t', msg_l3)
        print('msg_l4 \t', msg_l4)
        print('msg_enc ', msg_enc)
        print('msg_dec ', msg_dec)
        print()



# EOF
