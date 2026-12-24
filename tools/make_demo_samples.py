# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy"]
# ///
"""GPC / UV-Vis / FTIR の同梱サンプルを合成する。

    uv run tools/make_demo_samples.py

装置のテキスト出力と同じ書式で、数値はすべて下の式と乱数から作る。
乱数の種を固定しているので、何度実行しても同じファイルになる。
DLS の demo.xlsx は tools/DlsSampleGenerator が作る。
"""

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
GPC_DIR = ROOT / "src/LabPlot.GPC/samples"
SPECTRUM_DIR = ROOT / "src/LabPlot.Spectrum/samples"


def write(path, lines, encoding):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(("\r\n".join(lines) + "\r\n").encode(encoding))
    print(path.relative_to(ROOT))


# ---------- GPC ----------

def cubic(center, log_m, slope, curvature):
    """log10 M = log_m + slope (t - center) + curvature (t - center)^3 を a..d に展開する。"""
    return {
        "a": curvature,
        "b": round(-3 * curvature * center, 8),
        "c": round(slope + 3 * curvature * center**2, 8),
        "d": round(log_m - slope * center - curvature * center**3, 8),
    }


CALIBRATION = {
    "Chloroform": {
        "A": cubic(17.0, 4.40, -0.32, -0.0020),
        "B": cubic(17.2, 4.40, -0.32, -0.0020),
    },
    "DMF": {
        "A": cubic(17.5, 4.50, -0.30, -0.0020),
        "B": cubic(17.7, 4.50, -0.30, -0.0020),
    },
}


def gpc_trace(t, coef, mn, dispersity, height, rng):
    """対数正規の重量分布を較正曲線で溶出時間に写したピークと、その平均分子量。"""
    log_m = np.polyval([coef[k] for k in "abcd"], t)
    slope = np.polyval([3 * coef["a"], 2 * coef["b"], coef["c"]], t)
    sigma = np.sqrt(np.log(dispersity)) / np.log(10)
    # 重量分布 dw/dlogM の中心は sqrt(Mn Mw)
    peak_log_m = np.log10(mn * np.sqrt(dispersity))
    dw_dt = np.exp(-((log_m - peak_log_m) ** 2) / (2 * sigma**2)) * np.abs(slope)

    w = dw_dt / dw_dt.sum()
    m = 10.0**log_m
    moments = [(w * m**k).sum() for k in (-1, 0, 1, 2, 3)]
    averages = [moments[i + 1] / moments[i] for i in range(4)]  # Mn, Mw, Mz, Mz+1

    solvent = 0.10 * np.exp(-((t - 25.0) ** 2) / (2 * 0.12**2))
    solvent -= 0.05 * np.exp(-((t - 25.5) ** 2) / (2 * 0.15**2))
    drift = 0.004 * t / t[-1]
    noise = rng.normal(0, 0.0008, t.size)
    signal = height * (dw_dt / dw_dt.max() + solvent + drift + noise)
    return np.rint(signal * 1000).astype(int), averages


def write_gpc(name, mn, dispersity, seed):
    rng = np.random.default_rng(seed)
    t = np.arange(3601) / 120
    traces = {
        det: gpc_trace(t, CALIBRATION["DMF"][det], mn, dispersity, height, rng)
        for det, height in (("A", 60.0), ("B", 25.0))
    }

    lines = [
        "[Header]",
        "Application Name\tLabSolutions",
        "Version\t5.92",
        f"Data File Name\t{name}.lcd",
        "Output Date\t2026/01/01",
        "Output Time\t00:00:00",
        "",
        "[Configuration]",
        "Instrument Name\tSynthetic demo data",
        "# of Detectors\t2",
        "Detector ID\tDetector A\tDetector B",
        "Detector Name\tDetector A\tDetector B",
        "# of Channels\t1\t1",
        "",
    ]
    for det, (_, (m_n, m_w, m_z, m_z1)) in traces.items():
        row = (
            f"{m_n:.0f}\t{m_w:.0f}\t{m_z:.0f}\t{m_z1:.0f}\t0\t{m_w / m_n:.5f}"
            f"\t0.00000\t{m_z / m_w:.5f}\t1.00000\t100.0000"
        )
        lines += [
            f"[Average Molecular Weight Table(Detector {det})]",
            "# of Peaks\t1",
            "Peak#\tMn\tMw\tMz\tMz1\tMv\tMw/Mn\tMv/Mn\tMz/Mw\tI.Visc\t%",
            f"Total\t{row}",
            f"1\t{row}",
            "",
        ]
    for det, (counts, _) in traces.items():
        lines += [
            f"[LC Chromatogram(Detector {det}-Ch1)]",
            "Interval(msec)\t500",
            f"# of Points\t{t.size}",
            "Start Time(min)\t0.000",
            "End Time(min)\t30.000",
            "Intensity Units\tmV",
            "Intensity Multiplier\t0.001",
            "R.Time (min)\tIntensity",
            *(f"{x:.5f}\t{y}" for x, y in zip(t, counts)),
            "",
        ]
    write(GPC_DIR / f"{name}.txt", lines, "utf-8")


# ---------- UV-Vis / FTIR ----------

def write_jasco(path, header, x, y, footer, sep):
    # y は書き出す桁に丸めてから見出しの FIRSTY / MAXY / MINY を取る
    y = np.round(y, 4)
    head = {
        "TITLE": "",
        "DATA TYPE": header.get("DATA TYPE", ""),
        "ORIGIN": "JASCO",
        "OWNER": "",
        "DATE": "26/01/01",
        "TIME": "00:00:00",
        "SPECTROMETER/DATA SYSTEM": header.get("SYSTEM", ""),
        "RESOLUTION": "",
        "DELTAX": header.get("DELTAX", ""),
        "XUNITS": header["XUNITS"],
        "YUNITS": header["YUNITS"],
        "FIRSTX": f"{x[0]:.4f}",
        "LASTX": f"{x[-1]:.4f}",
        "NPOINTS": x.size,
        "FIRSTY": f"{y[0]:.4f}",
        "MAXY": f"{y.max():.4f}",
        "MINY": f"{y.min():.4f}",
    }
    lines = [f"{k}{sep}{v}" for k, v in head.items()]
    lines.append("XYDATA")
    lines += [f"{a:.4f}{sep}{b:.4f}" for a, b in zip(x, y)]
    lines += ["", "[コメント情報]", f"試料名{sep}Synthetic demo data", "", "[測定情報]"]
    lines += [f"{k}{sep}{v}" for k, v in footer.items()]
    write(path, lines, "cp932")


def write_uvvis():
    rng = np.random.default_rng(11)
    nm = np.arange(800, 199, -1, dtype=float)
    ev = 1239.84 / nm
    bands = [(3.75, 0.20, 0.62), (4.75, 0.25, 1.05), (5.95, 0.35, 0.80)]  # eV, 幅, 吸光度
    a = sum(h * np.exp(-((ev - e0) ** 2) / (2 * s**2)) for e0, s, h in bands)
    a += 0.004 + rng.normal(0, 0.0006, nm.size)
    write_jasco(
        SPECTRUM_DIR / "demo_uvvis_scan.txt",
        {"SYSTEM": "JASCO Corp., V-750, Rev. 1.00", "DELTAX": "-1",
         "XUNITS": "NANOMETERS", "YUNITS": "ABSORBANCE"},
        nm, a,
        {"機種名": "V-750", "測光モード": "Abs", "走査速度": "200 nm/min"},
        "\t",
    )


def write_turbidity():
    """LCST 型の濁度曲線。降温側の転移を 1.4 K 低くして、ヒステリシスを付ける。"""
    rng = np.random.default_rng(12)
    grid = np.arange(26, 38.01, 0.25)
    for name, temps, tc, width in (
        ("demo_heating", grid, 32.6, 0.45),
        ("demo_cooling", grid[::-1], 31.2, 0.60),
    ):
        temps = temps + rng.normal(0, 0.02, temps.size)
        transmittance = 4.0 + 95.5 / (1 + np.exp((temps - tc) / width))
        transmittance += rng.normal(0, 0.12, temps.size)
        write_jasco(
            SPECTRUM_DIR / f"{name}.txt",
            {"SYSTEM": "JASCO Corp., V-750, Rev. 1.00",
             "XUNITS": "Temperature[C]", "YUNITS": "TRANSMITTANCE"},
            temps, transmittance,
            {"機種名": "V-750", "測光モード": "%T", "測定波長": "500 nm", "温度勾配": "0.5 C/min"},
            "\t",
        )


def write_ftir():
    """水酸基をもつ高分子のエステル化を想定した、反応前後の ATR スペクトル。"""
    rng = np.random.default_rng(13)
    k = 499.4729 + 0.964233 * np.arange(3839)
    # 波数, 半値半幅, 吸光度
    common = [(2955, 22, 0.075), (2925, 20, 0.060), (2870, 18, 0.045),
              (1455, 14, 0.060), (1375, 12, 0.035), (840, 14, 0.030)]
    before = [(1060, 28, 0.230), (1125, 22, 0.110)]
    after = [(1735, 11, 0.300), (1240, 18, 0.210), (1165, 18, 0.170),
             (1060, 26, 0.120), (1125, 22, 0.040)]
    for name, bands, hydroxyl in (
        ("demo_ftir_before", common + before, 0.160),
        ("demo_ftir_after", common + after, 0.012),
    ):
        a = sum(h / (1 + ((k - k0) / g) ** 2) for k0, g, h in bands)
        a += hydroxyl * np.exp(-((k - 3350) ** 2) / (2 * 130**2))
        a += 0.002 + rng.normal(0, 0.0004, k.size)
        write_jasco(
            SPECTRUM_DIR / f"{name}.csv",
            {"DATA TYPE": "INFRARED SPECTRUM", "DELTAX": "0.964233",
             "XUNITS": "1/CM", "YUNITS": "TRANSMITTANCE"},
            k, 100 * 10.0**-a,
            {"機種名": "FT/IR-4100typeA", "積算回数": "64", "分解": "4 cm-1"},
            ",",
        )


if __name__ == "__main__":
    write_gpc("demo_PNIPAM_narrow_DMF", mn=20_000, dispersity=1.12, seed=1)
    write_gpc("demo_PNIPAM_broad_DMF", mn=45_000, dispersity=1.80, seed=2)
    write(GPC_DIR / "standard_curve.json",
          json.dumps(CALIBRATION, indent=2).splitlines(), "utf-8")
    write_uvvis()
    write_turbidity()
    write_ftir()
