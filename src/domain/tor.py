"""Wybrano 3 mapy torów"""
from dataclasses import dataclass
from PIL import Image
from src.domain.wyjatki import NiepoprawneParametryError


@dataclass(frozen=True)
class KonfiguracjaToru:

    nazwa: str
    sciezka_obrazu: str
    start_x: float
    start_y: float
    kat_startowy: float
    meta_x: float
    meta_y_min: float
    meta_y_max: float
    checkpoint_x: float
    checkpoint_y_min: float
    checkpoint_y_max: float


class Tor:
    """
    Uniwersalna klasa toru wyścigowego. Obsługuje dowolną mapę
    na podstawie przekazanej siatki nawierzchni lub konfiguracji.
    """

    def __init__(self, siatka_nawierzchni: list[list[str]], konfiguracja: KonfiguracjaToru):
        if not siatka_nawierzchni or not siatka_nawierzchni[0]:
            raise NiepoprawneParametryError("Siatka toru nie może być pusta.")

        self._siatka = siatka_nawierzchni
        self._wysokosc = len(siatka_nawierzchni)
        self._szerokosc = len(siatka_nawierzchni[0])
        self._konfig = konfiguracja

    @staticmethod
    def _klasyfikuj_piksel(r: int, g: int, b: int) -> str:
        # Oliwkowa / klasyczna zieleń -> trawa
        if g > b + 35 and g > r - 15:
            return "trawa"
        # Piaskowy / żółtawy kolor (np. tor pustynny) -> szuter
        if r > 180 and g > 140 and b < 100:
            return "szuter"
        # Czerwone tarki -> szuter
        if r > 160 and g < 80 and b < 80:
            return "szuter"
        # Reszta (szary, czarny, białe linie) -> asfalt
        return "asfalt"

    @classmethod
    def z_konfiguracji(
        cls,
        konfig: KonfiguracjaToru,
        szerokosc_docelowa: int = 1200,
        wysokosc_docelowa: int = 600,
    ) -> "Tor":
        """Tworzy obiekt Tor na podstawie wybranej konfiguracji mapy."""
        try:
            obraz = Image.open(konfig.sciezka_obrazu).convert("RGB")
        except OSError as e:
            raise NiepoprawneParametryError(f"Nie udało się wczytać toru '{konfig.nazwa}': {e}")

        obraz = obraz.resize((szerokosc_docelowa, wysokosc_docelowa), Image.Resampling.NEAREST)
        piksele = obraz.load()

        siatka = []
        for y in range(wysokosc_docelowa):
            wiersz = [cls._klasyfikuj_piksel(*piksele[x, y]) for x in range(szerokosc_docelowa)]
            siatka.append(wiersz)

        return cls(siatka_nawierzchni=siatka, konfiguracja=konfig)

    @property
    def nazwa(self) -> str:
        return self._konfig.nazwa

    @property
    def sciezka_obrazu(self) -> str:
        return self._konfig.sciezka_obrazu

    @property
    def start_x(self) -> float:
        return self._konfig.start_x

    @property
    def start_y(self) -> float:
        return self._konfig.start_y

    @property
    def kat_startowy(self) -> float:
        return self._konfig.kat_startowy

    @property
    def szerokosc(self) -> int:
        return self._szerokosc

    @property
    def wysokosc(self) -> int:
        return self._wysokosc

    def pobierz_nawierzchnie(self, x: float, y: float) -> str:
        ix, iy = int(x), int(y)
        if ix < 0 or ix >= self._szerokosc or iy < 0 or iy >= self._wysokosc:
            return "banda"
        return self._siatka[iy][ix]

    def czy_na_mecie(self, x: float, y: float) -> bool:
        if self.pobierz_nawierzchnie(x, y) == "banda":
            return False
        return (
            abs(x - self._konfig.meta_x) <= 20.0
            and self._konfig.meta_y_min <= y <= self._konfig.meta_y_max
        )

    def czy_na_punkcie_kontrolnym(self, x: float, y: float) -> bool:
        if self.pobierz_nawierzchnie(x, y) == "banda":
            return False
        return (
            abs(x - self._konfig.checkpoint_x) <= 40.0
            and self._konfig.checkpoint_y_min <= y <= self._konfig.checkpoint_y_max
        )