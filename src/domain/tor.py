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
