"""Zufallsquelle isq_rng: eingefrorene Werte (H13 des Plans) und Vorlagentreue."""
import hashlib
from pathlib import Path

import isq_rng as R

# SHA-256 der ersten 83 Zeilen von isq_rng.py (= die Vorlage tools/templates/rng_splitmix64_exact.py der Website, byte-gleich; Zeilenenden normalisiert).
VORLAGE_ZEILEN = 83
VORLAGE_SHA256 = "d69b2b2fd67c1234cc0d79249676a662a2189d02803eea7d2edfb04b7a505a3f"
MIX_701 = 10817938129738334530  # mix_seed(701, 12, 20, 1, 0)
MIX_100001 = 5121737313992197645  # mix_seed(100001, 14, 50, 1, 1, 0): erste Instanz der Voreinstellungen (n 14, p 0,5, W 1)


def test_vorlage_ist_unveraendert():
    text = (Path(R.__file__).read_bytes()).replace(b"\r\n", b"\n").split(b"\n")
    kopf = b"\n".join(text[:VORLAGE_ZEILEN]) + b"\n"
    assert hashlib.sha256(kopf).hexdigest() == VORLAGE_SHA256


def test_referenzfolge_seed_0():
    r = R.SplitMix64(0)
    assert [r.next_u64() for _ in range(3)] == [0xE220A8397B1DCDAF, 0x6E789E6AA1B965F4, 0x06C45D188009454F]


def test_mix_seed_start_und_teile():
    assert R.mix_seed() == 0
    assert R.mix_seed(0) == R.SplitMix64(R.GAMMA).next_u64()
    assert R.mix_seed(1, 2) != R.mix_seed(2, 1)
    assert R.mix_seed(1, 2) != R.mix_seed(1, 3)


def test_mix_seed_eingefroren():
    assert R.mix_seed(701, 12, 20, 1, 0) == MIX_701


def test_mix_seed_unterscheidet_sich_vom_tsg_rng():
    """Das mix_seed von tsg_rng (Start 0x1234567, XOR) ist ein anderes: dieselben Teile geben hier einen anderen Zufalls-Seed."""
    s = 0x1234567
    for p in (701, 12, 20, 1, 0):
        s = R.SplitMix64(s ^ ((p * R.GAMMA) & R.MASK)).next_u64()
    assert s != R.mix_seed(701, 12, 20, 1, 0)


def test_randint_bereich_und_formel():
    r = R.SplitMix64(1)
    werte = [r.randint(1, 100) for _ in range(2000)]
    assert min(werte) == 1 and max(werte) == 100
    a, b = R.SplitMix64(5), R.SplitMix64(5)
    assert a.randint(3, 9) == 3 + b.below(7)
    assert R.SplitMix64(9).randint(4, 4) == 4


def test_random_liegt_in_0_bis_1_und_ist_stabil():
    r = R.SplitMix64(12345)
    u = [r.random() for _ in range(1000)]
    assert all(0.0 <= v < 1.0 for v in u)
    assert R.SplitMix64(12345).random() == u[0]
    assert abs(sum(u) / 1000 - 0.5) < 0.05


def test_erste_voreinstellungsinstanz_eingefroren():
    import isq_model as M

    assert R.mix_seed(100001, 14, 50, 1, 1, 0) == MIX_100001
    assert len(M.gnp_kanten(M.instanz_rng(100001, 14, 50, 1, 1, 0), 14, 0.5, 1)) == 52
