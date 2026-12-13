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
    meta_x_min: float
    meta_x_max: float
    meta_y_min: float
    meta_y_max: float
    checkpoint_x_min: float
    checkpoint_x_max: float
    checkpoint_y_min: float
    checkpoint_y_max: float
    nawierzchnia_zewnetrzna: str = "trawa"


DOSTEPNE_TORY = {
    "tor_1": KonfiguracjaToru(
        nazwa="Tor Klasyczny",
        sciezka_obrazu="assets/tor_1.png",
        start_x=460.0,
        start_y=227.0,
        kat_startowy=0.0,
        meta_x_min=500.0,
        meta_x_max=520.0,
        meta_y_min=185.0,
        meta_y_max=270.0,
        checkpoint_x_min=490.0,
        checkpoint_x_max=530.0,
        checkpoint_y_min=306.0,
        checkpoint_y_max=427.0,
        nawierzchnia_zewnetrzna="trawa",
    ),
    "tor_2": KonfiguracjaToru(
        nazwa="Tor Szybki",
        sciezka_obrazu="assets/tor_2.png",
        start_x=264.0,
        start_y=410.0,
        kat_startowy=270.0,
        meta_x_min=222.0,
        meta_x_max=307.0,
        meta_y_min=350.0,
        meta_y_max=368.0,
        checkpoint_x_min=734.0,
        checkpoint_x_max=838.0,
        checkpoint_y_min=340.0,
        checkpoint_y_max=420.0,
        nawierzchnia_zewnetrzna="trawa",
    ),
    "tor_3": KonfiguracjaToru(
        nazwa="Tor Pustynny",
        sciezka_obrazu="assets/tor_3.png",
        start_x=530.0,
        start_y=540.0,
        kat_startowy=180.0,
        meta_x_min=466.0,
        meta_x_max=485.0,
        meta_y_min=499.0,
        meta_y_max=581.0,
        checkpoint_x_min=590.0,
        checkpoint_x_max=630.0,
        checkpoint_y_min=88.0,
        checkpoint_y_max=169.0,
        nawierzchnia_zewnetrzna="szuter",
    ),
    "tor_4": KonfiguracjaToru(
        nazwa="Tor Uliczny",
        sciezka_obrazu="assets/tor_4.png",
        start_x=723.0,
        start_y=330.0,
        kat_startowy=90.0,
        meta_x_min=682.0,
        meta_x_max=764.0,
        meta_y_min=375.0,
        meta_y_max=395.0,
        checkpoint_x_min=189.0,
        checkpoint_x_max=340.0,
        checkpoint_y_min=320.0,
        checkpoint_y_max=400.0,
        nawierzchnia_zewnetrzna="trawa",
    ),
}



import os
import sys


def sciezka_zasobu(wzgledna_sciezka: str) -> str:
    baza = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(baza, wzgledna_sciezka)




class Tor:
    def __init__(self, siatka_nawierzchni: list[list[str]], konfiguracja: KonfiguracjaToru):
        if not siatka_nawierzchni or not siatka_nawierzchni[0]:
            raise NiepoprawneParametryError("Siatka toru nie moze byc pusta.")
        if konfiguracja.nawierzchnia_zewnetrzna not in ("trawa", "szuter"):
            raise NiepoprawneParametryError("Nawierzchnia zewnetrzna musi byc trawa lub szutrem.")

        self._siatka = siatka_nawierzchni
        self._wysokosc = len(siatka_nawierzchni)
        self._szerokosc = len(siatka_nawierzchni[0])
        self._konfig = konfiguracja

    @staticmethod
    def _klasyfikuj_piksel(
        r: int,
        g: int,
        b: int,
        kolor_tla: tuple[int, int, int],
        nawierzchnia_zewnetrzna: str,
    ) -> str:
        if (
            abs(r - kolor_tla[0]) <= 20
            and abs(g - kolor_tla[1]) <= 20
            and abs(b - kolor_tla[2]) <= 20
        ):
            return nawierzchnia_zewnetrzna
        if g > r + 25 and g > b + 25:
            return "trawa"
        if r > 200 and g > 190 and b < 180 and (r - b) > 50:
            return "szuter"
        if abs(r - g) < 25 and abs(g - b) < 25 and r > 75:
            return "asfalt"
        if r > 160 and g < 85 and b < 85:
            return "asfalt"
        return nawierzchnia_zewnetrzna

    @classmethod
    def z_konfiguracji(
        cls,
        konfig: KonfiguracjaToru,
        szerokosc_docelowa: int = 1000,
        wysokosc_docelowa: int = 700,
    ) -> "Tor":
        try:
            obraz = Image.open(konfig.sciezka_obrazu).convert("RGB")
        except OSError as e:
            raise NiepoprawneParametryError(f"Nie udalo sie wczytac toru '{konfig.nazwa}': {e}")

        obraz = obraz.resize((szerokosc_docelowa, wysokosc_docelowa), Image.Resampling.NEAREST)
        piksele = obraz.load()
        kolor_tla = piksele[10, 10]

        siatka = []
        for y in range(wysokosc_docelowa):
            wiersz = []
            for x in range(szerokosc_docelowa):
                r, g, b = piksele[x, y]
                nawierzchnia = cls._klasyfikuj_piksel(
                    r, g, b, kolor_tla, konfig.nawierzchnia_zewnetrzna
                )
                wiersz.append(nawierzchnia)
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
            return self._konfig.nawierzchnia_zewnetrzna
        return self._siatka[iy][ix]

    def czy_na_mecie(self, x: float, y: float) -> bool:
        return (
            self._konfig.meta_x_min <= x <= self._konfig.meta_x_max
            and self._konfig.meta_y_min <= y <= self._konfig.meta_y_max
        )

    def czy_na_punkcie_kontrolnym(self, x: float, y: float) -> bool:
        return (
            self._konfig.checkpoint_x_min <= x <= self._konfig.checkpoint_x_max
            and self._konfig.checkpoint_y_min <= y <= self._konfig.checkpoint_y_max
        )
