# Usugumori

**Plot and analyse GPC, UV-Vis, FTIR, DLS and NMR data in one desktop app, straight from the files your instruments export.**

[日本語版 README](README.ja.md) · [Download](https://github.com/arimineyuragi/Usugumori/releases/latest) · [User guide (Japanese)](docs/user-guide/README.md)

![Cloud points and hysteresis from a heating and cooling scan](docs/user-guide/images/spectrum/15-temperature-hysteresis.png)

Usugumori (薄曇り, "thin haze") is named after the moment a polymer solution starts to turn cloudy. It is written by a polymer chemist for everyday lab work: open the exported file, get the number you need, and save a figure you can put in a paper.

## What it does

| Module | Reads | Gives you |
| --- | --- | --- |
| **GPC** | Shimadzu LabSolutions TXT, `Time, Signal` CSV / TSV | Molecular weight distributions from your calibration curve, Mn, Mw, Đ |
| **UV-Vis / FTIR** | JASCO TXT / CSV (V-750, FT/IR-4100) | Cloud points and hysteresis, λmax, IR peak picking and assignment, Beer–Lambert calibration, baseline-corrected integration |
| **DLS** | Malvern Zetasizer XLSX | Size distributions, cumulant analysis (Z-average, PdI), size distributions from the correlation function, temperature and concentration series |
| **NMR** | JEOL `.jdf` (processed 1D) | Overlaid and stacked spectra, peak picking, relative integrals, shift referencing |
| **Viewer** | Any CSV / TSV / XLSX, or a table pasted from Excel | Quick overlays with log axes, a second y-axis, normalisation and offsets |

Cloud points can be taken from a transmittance threshold, the maximum of the first or second derivative, or a Boltzmann sigmoid fit.

Every module exports 300 dpi PNG or SVG figures and saves its settings to a session file, so a figure can be reopened and adjusted later. Analysis results can be written to CSV, and to XLSX in every module except NMR.

| GPC | FTIR |
| --- | --- |
| ![Molecular weight distributions of two samples](docs/user-guide/images/gpc/20-mw-display.png) | ![IR peak picking](docs/user-guide/images/spectrum/17-ir-peaks.png) |
| **DLS** | **NMR** |
| ![Size distribution](docs/user-guide/images/dls/10-data-loaded.png) | ![NMR peak picking and integration](docs/user-guide/images/nmr/30-analysis.png) |

## Install

Download the zip for Windows (x64), macOS (Apple silicon) or Linux (x64) from [Releases](https://github.com/arimineyuragi/Usugumori/releases/latest), unzip it and run `Usugumori`. No .NET installation is needed.

On macOS, install from Terminal instead. The app is not signed, and macOS refuses to open a copy downloaded with a browser.

```bash
curl -L https://github.com/arimineyuragi/Usugumori/releases/latest/download/Usugumori-macos-arm64.zip -o /tmp/Usugumori.zip && ditto -x -k /tmp/Usugumori.zip /Applications/
```

The interface is currently in Japanese only.

## Try it without an instrument

The `samples/` folder in the download has data for GPC, UV-Vis, FTIR, DLS and the Viewer. All of it is synthetic. [`tools/make_demo_samples.py`](tools/make_demo_samples.py) generates the GPC, UV-Vis and FTIR files, and [`tools/DlsSampleGenerator`](tools/DlsSampleGenerator) the DLS workbook. To reproduce the figure at the top, open `demo_heating.txt` and `demo_cooling.txt` together in the UV-Vis module.

## Build from source

You need the .NET 10 SDK.

```bash
dotnet run --project src/LabPlot.Shell.Avalonia
```

The app is written in C# with [Avalonia](https://avaloniaui.net/) and [ScottPlot](https://scottplot.net/). Project and namespace names in the source are `LabPlot.*`. See [docs/development.md](docs/development.md) (Japanese) for the repository layout, tests and packaging.

## License

[MIT](LICENSE)
