# Usugumori

**GPC・UV-Vis・FTIR・DLS・NMR の測定データを、装置が書き出したファイルのまま開いて、作図と解析ができるデスクトップアプリです。**

[English README](README.md) · [ダウンロード](https://github.com/arimineyuragi/Usugumori/releases/latest) · [ユーザーガイド](docs/user-guide/README.md)

![昇温・降温の透過率曲線から求めた曇点とヒステリシス](docs/user-guide/images/spectrum/15-temperature-hysteresis.png)

名前は、高分子溶液が曇りはじめる様子にちなんだ「薄曇り」です。高分子化学の研究者が、日々の実験のために作っています。測定ファイルを開き、必要な数値を読み取り、論文に載せられる図を保存するところまでを一つのアプリで行えます。

## できること

| モジュール | 読み込めるファイル | 解析 |
| --- | --- | --- |
| **GPC** | 島津 LabSolutions の TXT、`Time, Signal` 形式の CSV / TSV | 較正曲線による分子量分布、Mn、Mw、Đ |
| **UV-Vis / FTIR** | 日本分光の TXT / CSV（V-750、FT/IR-4100） | 曇点とヒステリシス、λmax、IR のピーク検出と帰属、Beer–Lambert 検量線、ベースライン補正つきの積分 |
| **DLS** | Malvern Zetasizer の XLSX | 粒径分布、キュムラント解析（Z-average、PdI）、相関関数からの粒径分布、温度・濃度の系列 |
| **NMR** | 日本電子の `.jdf`（処理済みの 1D） | 重ね描きとスタック表示、ピーク検出、積分比、化学シフトの基準合わせ |
| **Viewer** | 任意の CSV / TSV / XLSX、Excel からの貼り付け | 重ね描き、対数軸、第 2 縦軸、正規化、オフセット |

曇点の求め方は、透過率の閾値、1 次微分または 2 次微分の極大、Boltzmann 関数の当てはめから選べます。

どのモジュールでも、図を 300 dpi の PNG か SVG で保存できます。解析条件をセッションファイルに残せるので、後から開いて図を直せます。解析結果は CSV に、NMR 以外では XLSX にも書き出せます。

| GPC | FTIR |
| --- | --- |
| ![2 試料の分子量分布](docs/user-guide/images/gpc/20-mw-display.png) | ![IR のピーク検出](docs/user-guide/images/spectrum/17-ir-peaks.png) |
| **DLS** | **NMR** |
| ![粒径分布](docs/user-guide/images/dls/10-data-loaded.png) | ![NMR のピーク検出と積分](docs/user-guide/images/nmr/30-analysis.png) |

## インストール

[Releases](https://github.com/arimineyuragi/Usugumori/releases/latest) から Windows（x64）・macOS（Apple シリコン）・Linux（x64）の zip を取得し、解凍して `Usugumori` を起動します。.NET のインストールは不要です。

macOS では、ターミナルからインストールしてください。署名していないアプリなので、ブラウザでダウンロードしたものは macOS が起動を止めます。

```bash
curl -L https://github.com/arimineyuragi/Usugumori/releases/latest/download/Usugumori-macos-arm64.zip -o /tmp/Usugumori.zip && ditto -x -k /tmp/Usugumori.zip /Applications/
```

詳しい手順は[インストールのページ](docs/user-guide/installation.md)にあります。

## サンプルデータ

配布物の `samples/` に、GPC・UV-Vis・FTIR・DLS・Viewer 用のデータが入っています。すべて合成データで、GPC・UV-Vis・FTIR は [`tools/make_demo_samples.py`](tools/make_demo_samples.py)、DLS は [`tools/DlsSampleGenerator`](tools/DlsSampleGenerator) で作っています。先頭の図は、UV-Vis モジュールで `demo_heating.txt` と `demo_cooling.txt` を重ねて開くと再現できます。

## ソースからのビルド

.NET 10 SDK が必要です。

```bash
dotnet run --project src/LabPlot.Shell.Avalonia
```

C# と [Avalonia](https://avaloniaui.net/)、[ScottPlot](https://scottplot.net/) で書いています。ソースコードのプロジェクト名と名前空間は `LabPlot.*` です。構成・テスト・配布の手順は [docs/development.md](docs/development.md) を参照してください。

## ライセンス

[MIT](LICENSE)
