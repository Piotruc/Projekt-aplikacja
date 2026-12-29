#klasa Wyscig łączy obiekt Tor oraz dwa obiekty Pojazd i pilnuje zasad rozgrywki
from dataclasses import field
from dataclasses import dataclass
import math 
from src.domain import tor
from src.domain.wyjatki import NiepoprawneParametryError
from src.domain.pojazd import Pojazd
from src.domain.wyjatki import WyscigZakonczonyError



@dataclass (frozen=True) #obiekt tylko do odczytu, nie trzeba generowac __init___
class Sterowanie:
    """Flagi sterowania jednym pojazdem w pojedynczej klatce."""

    gaz_: bool
    hamulec_: bool
    skret_lewo_: float  
    skret_prawo_: float  

@dataclass
class Stanuczestnika:
    """Postęp pojedynczego gracza w trakcie wyścigu."""

    nazwa: str
    pojazd: Pojazd
    zaliczony_checkpoint: bool = False
    czas_biezacego_okrazenia: float = 0.0
    ukonczyl: bool = False
    czas_koncowy: float | None = None
    aktualna_nawierzchnia:str = "asfalt"
    czasy_okrazen: list[float] = field(default_factory=list)

