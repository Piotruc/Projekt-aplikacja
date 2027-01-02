#klasa Wyscig łączy obiekt Tor oraz dwa obiekty Pojazd i pilnuje zasad rozgrywki
from dataclasses import field, dataclass
import math 
from src.domain.tor import Tor
from src.domain.wyjatki import NiepoprawneParametryError, WyscigZakonczonyError
from src.domain.pojazd import Pojazd



@dataclass(frozen=True) #obiekt tylko do odczytu, nie trzeba generowac __init___
class Sterowanie:
    """Flagi sterowania jednym pojazdem w pojedynczej klatce."""

    gaz: bool = False
    hamulec: bool = False
    skret_lewo: bool = False
    skret_prawo: bool = False


@dataclass
class StanUczestnika:
    """Postęp pojedynczego gracza w trakcie wyścigu."""

    nazwa: str
    pojazd: Pojazd
    zaliczony_checkpoint: bool = False
    czas_biezacego_okrazenia: float = 0.0
    ukonczyl: bool = False
    czas_koncowy: float | None = None
    aktualna_nawierzchnia:str = "asfalt"
    czasy_okrazen: list[float] = field(default_factory=list)



class Wyscig:
    def __init__(self, tor: Tor, pojazd_1: Pojazd, pojazd_2: Pojazd, liczba_okrazen: int = 4,nazwa_1: str = "Gracz 1", nazwa_2: str = "Gracz 2"):

        if not isinstance(liczba_okrazen, int) or isinstance(liczba_okrazen, bool) or liczba_okrazen <= 0:
            raise NiepoprawneParametryError("Liczba okrazen musi być liczbą całkowitą większą od zera")
        if pojazd_1 is pojazd_2:
            raise NiepoprawneParametryError("Pojazdy nie mogą być tym samym obiektem")
        if not nazwa_1 or not nazwa_1.strip():
            raise NiepoprawneParametryError("Nazwa gracza 1 nie moze byc pusta")
        if not nazwa_2 or not nazwa_2.strip():
            raise NiepoprawneParametryError("Nazwa gracza 2 nie moze byc pusta")
        self._tor = tor
        self._liczba_okrazen = liczba_okrazen
        self._czas_wyscigu = 0.0
        self._zwyciezca: str | None = None
        self._zakonczony = False
        self._uczestnicy = (StanUczestnika(nazwa=nazwa_1, pojazd=pojazd_1),StanUczestnika(nazwa=nazwa_2, pojazd=pojazd_2))
        self._ustaw_na_starcie()

    def _ustaw_na_starcie(self)->None: #jest to metoda wewnetrza ktorej uzwamy jej tylko w tej klasie
        #w tej metodzie ustawiamy pojazdy na starcie w odpowiedni sposób
        odstep = 16.0
        kat_startowy = self._tor.kat_startowy   
        alfa = math.radians(kat_startowy + 90.0)
        dx = odstep * math.cos(alfa)
        dy = odstep * math.sin(alfa)

        start_x = self._tor.start_x
        start_y = self._tor.start_y

        self._uczestnicy[0].pojazd.ustaw_na_starcie(start_x-dx, start_y-dy, kat_startowy)
        self._uczestnicy[1].pojazd.ustaw_na_starcie(start_x+dx, start_y+dy, kat_startowy)

        for uczestnik in self._uczestnicy:
            uczestnik.aktualna_nawierzchnia = self._tor.pobierz_nawierzchnie(uczestnik.pojazd.x,uczestnik.pojazd.y)


        