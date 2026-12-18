# Crop classification in Poland, 2025

**Dariusz Gozdowski · Warsaw University of Life Sciences – SGGW**  
Research software v34 · Python 3.12 · [Companion dataset, Mendeley Data V1](https://doi.org/10.17632/gzjdwmkk94.1)

How does agreement with declared crop type vary with effective parcel width? These tools compare AlphaEarth Foundations and Sentinel-2 representations for 6,323 held-out records covering 20 classes in Poland. Effective width is twice parcel area divided by perimeter.

| Model | Representation | Correct | Overall accuracy | Macro-F1 |
|---|---|---:|---:|---:|
| M1 | AlphaEarth | 3,158 | 49.94% | 48.54% |
| M2 | Sentinel-2, 10 m bands | 3,680 | 58.20% | 56.96% |
| M3 | Sentinel-2, full | 4,117 | 65.11% | 64.35% |
| M4 | M1 + M3 | 4,166 | 65.89% | 65.15% |
| M5 | Sentinel-2, April–September | 4,039 | 63.88% | 63.09% |

![Classification agreement by effective width](docs/Fig03_width.png)

Full Sentinel-2 agreement ranged from 39.06% below 10 m to 79.21% at 50 m or wider. These are associations in a class-stratified test sample. They do not estimate national crop shares or causal effects.

## Reproduce the results

Use the dataset file `ARiMR_2025_v33_11_Mendeley.zip` from the linked record or the identical author copy. The DOI may be inactive while the submission is under moderation. Keep the ZIP outside the repository. Run these commands from the project root using Python 3.12 and adjust the path to your copy.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/inputs.py ../ARiMR_2025_v33_11_Mendeley.zip
python -m unittest discover -s tests -v
python src/run_all.py
```

In Windows Command Prompt use `.venv\Scripts\activate.bat` for activation. The importer checks SHA-256 digests and copies 36 CSV files and one national outline to `data/`. It never runs code from the ZIP. The integration test skips without data. Calculations work offline once packages and inputs are available.

Open `results/report.html` in a browser. Each run refreshes 35 tables and 13 figures in PNG and PDF. For an interactive run, install JupyterLab with `python -m pip install jupyterlab`, launch `python -m jupyter lab notebooks/reproduce_results.ipynb` and run all cells after importing the data.

## Geographic interpretation

![Exploratory regional agreement on the 100 km grid](docs/FigS09_regional.png)

Only 14 grid cells with at least 100 test records and five occupied test blocks are displayed. These cells do not follow provincial borders. The comparisons cannot establish regional shifts in phenology.

## Scope and credit

The software recalculates metrics from counts, checks grouped results and renders archived estimates. Training, parcel-level feature extraction and spatial bootstrap resampling require original private inputs and are outside this workflow. The two nine-group matrices are supplied as rounded percentages. See [methods and sources](docs/methods.md).

Code is released under [MIT](LICENSE). The two study figures and accompanying study documentation are reproduced from the companion dataset under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source products retain their own terms. Cite the software using [CITATION.cff](CITATION.cff) and cite the dataset separately using DOI 10.17632/gzjdwmkk94.1. ChatGPT assisted with software and documentation preparation and technical checks.
