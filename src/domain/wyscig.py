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
    pod_prad: bool = False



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

    def _czy_prawidlowy_kierunek(self, kat_obrotu: float) -> bool:
        return math.cos(math.radians(kat_obrotu - self._tor.kat_startowy)) > 0

    def aktualizuj(self, dt: float, sterowanie_1: Sterowanie, sterowanie_2: Sterowanie) -> None:
        #ta metoda aktualizuje stan wyścigu w zależności od sterowania graczy i czasu dt
        if self._zakonczony:
            raise WyscigZakonczonyError("Nie można aktualizować wyścigu po jego zakończeniu")
        if dt <= 0:
            raise NiepoprawneParametryError("Czas dt musi byc większy od zera")
        self._czas_wyscigu += dt

        for uczestnik, sterowanie in zip(self._uczestnicy, (sterowanie_1, sterowanie_2)):
            if uczestnik.ukonczyl:
                continue
            self._aktualizuj_uczestnika(uczestnik, sterowanie, dt)    
        if all(u.ukonczyl for u in self._uczestnicy):
            self._zakonczony = True

    def _aktualizuj_uczestnika(self, uczestnik: StanUczestnika, sterowanie: Sterowanie, dt: float) -> None:
        pojazd = uczestnik.pojazd
        uczestnik.aktualna_nawierzchnia = self._tor.pobierz_nawierzchnie(pojazd.x, pojazd.y)

        if sterowanie.gaz:
            pojazd.przyspiesz(dt)
        if sterowanie.hamulec:
            pojazd.hamuj(dt)
        if sterowanie.skret_lewo and not sterowanie.skret_prawo:
            pojazd.skrec(-1, dt)
        elif sterowanie.skret_prawo and not sterowanie.skret_lewo:
            pojazd.skrec(1, dt)

        pojazd.aktualizuj_pozycje(dt, uczestnik.aktualna_nawierzchnia)
        nowe_x = max(0.0, min(pojazd.x, self._tor.szerokosc - 1.0))
        nowe_y = max(0.0, min(pojazd.y, self._tor.wysokosc - 1.0))

        if nowe_x != pojazd.x or nowe_y != pojazd.y:
            pojazd.ustaw_pozycje(nowe_x, nowe_y)
            pojazd.zatrzymaj()

        uczestnik.aktualna_nawierzchnia = self._tor.pobierz_nawierzchnie(pojazd.x, pojazd.y)
        uczestnik.czas_biezacego_okrazenia += dt

        if self._tor.czy_na_punkcie_kontrolnym(pojazd.x, pojazd.y):
            uczestnik.zaliczony_checkpoint = True

        na_mecie = self._tor.czy_na_mecie(pojazd.x, pojazd.y)
        dobry_kierunek = self._czy_prawidlowy_kierunek(pojazd.kat_obrotu)
        uczestnik.pod_prad = na_mecie and not dobry_kierunek

        if na_mecie and uczestnik.zaliczony_checkpoint and dobry_kierunek and pojazd.predkosc > 0.0:
            pojazd.zalicz_okrazenie()
            uczestnik.czasy_okrazen.append(uczestnik.czas_biezacego_okrazenia)
            uczestnik.czas_biezacego_okrazenia = 0.0
            uczestnik.zaliczony_checkpoint = False

            if pojazd.liczba_okrazen >= self._liczba_okrazen:
                uczestnik.ukonczyl = True
                uczestnik.czas_koncowy = self._czas_wyscigu
                if self._zwyciezca is None:
                    self._zwyciezca = uczestnik.nazwa


    @property
    def uczestnicy(self) -> tuple[StanUczestnika, StanUczestnika]:
        return self._uczestnicy
    @property
    def liczba_okrazen(self) -> int:
        return self._liczba_okrazen
    @property 
    def czas_wyscigu(self) -> float:
        return self._czas_wyscigu
    @property
    def zwyciezca(self) -> str | None:
        return self._zwyciezca
    @property
    def zakonczony(self) -> bool:
        return self._zakonczony
    @property
    def tor(self) -> Tor:
        return self._tor

    def resetuj(self) -> None:
        self._czas_wyscigu = 0.0
        self._zwyciezca = None
        self._zakonczony = False
        for uczestnik in self._uczestnicy:
            uczestnik.zaliczony_checkpoint = False
            uczestnik.czas_biezacego_okrazenia = 0.0
            uczestnik.ukonczyl = False
            uczestnik.czas_koncowy = None
            uczestnik.czasy_okrazen.clear()
            uczestnik.pod_prad = False
        self._ustaw_na_starcie()