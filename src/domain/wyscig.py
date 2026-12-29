#klasa Wyscig łączy obiekt Tor oraz dwa obiekty Pojazd i pilnuje zasad rozgrywki
from dataclasses import field
from dataclasses import dataclass
import math 
from src.domain import tor
from src.domain.wyjatki import NiepoprawneParametryError
from src.domain.pojazd import Pojazd
from src.domain.wyjatki import BladWysciguError
from src.domain.tor import Tor


@dataclass (frozen=True)
class Sterowanie:
    '''Klasa Sterowanie reprezentuje sterowanie pojazdem w wyścigu. Zawiera metody do przyspieszania, hamowania i skręcania pojazdu.'''

    def __init__(self, gaz: bool = False, hamulec: bool = False, skret_lewo: bool = False, skret_prawo: bool = False):
        self.gaz_ = gaz
        self.hamulec_ = hamulec
        self.skret_lewo_ = skret_lewo
        self.skret_prawo_ = skret_prawo

class Stan_uczestnika:
    '''Klasa Stan_uczestnika reprezentuje stan uczestnika wyścigu. Zawiera informacje o pojeździe, torze, odległości do mety oraz czasie wyścigu.'''

    def __init__(self, nazwa: str, pojazd:Pojazd, okrazenie: int=1, zaliczony_checkpoint: bool=False, czas_biezacego_okrazenia: float=0.0,
                  ukonczyl: bool=False, czas_koncowy: float | None=None, aktualna_nawierzchnia: str = "asfalt",
                    czasy_okrazen: list[float] = field(default_factory=list)):
        self.nazwa_ = nazwa
        self.pojazd = pojazd
        self.okrazenie = okrazenie
        self.zaliczony_checkpoint = zaliczony_checkpoint
        self.czas_biezacego_okrazenia = czas_biezacego_okrazenia
        self.ukonczyl = ukonczyl
        self.czas_koncowy = czas_koncowy
        self.aktualna_nawierzchnia = aktualna_nawierzchnia
        self.czasy_okrazen = czasy_okrazen