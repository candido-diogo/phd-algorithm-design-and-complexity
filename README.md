# Algorithm Design and Complexity — PhD Coursework

Academic repository for **Projeto e Complexidade de Algoritmos (PCA)**, PPGI2223, completed in 2026.1 during my PhD in Informatics at the University of Brasília (UnB), Brazil.

## Course archive | Acervo da disciplina

- [Course study outline / Roteiro de estudos](course/roteiro-de-estudos.md)
- [Personal study notes / Anotações pessoais em TXT](notes/README.md)
- [Bibliography and teaching materials / Bibliografia](references/README.md)

## Final project — Sentinel-2 NDVI algorithm complexity

**Análise de Complexidade de Algoritmos para Processamento de Imagens Sentinel-2 aplicado ao SIPIV: estudo de caso na RECOR.**

The work compares three explicit Python algorithms for estimating vegetation area by counting pixels with NDVI >= 0.30: a nested-loop sequential baseline, sequential recursive divide-and-conquer, and parallel processing of terminal blocks using a process pool. For an n × n image, all three perform Θ(n²) total work (Θ(N) for N pixels). The parallel implementation incurs additional process and data-copy overhead.

| Crop | Vegetation pixels | Baseline (s) | D&C sequential (s) | D&C parallel (s) |
|---:|---:|---:|---:|---:|
| 64 × 64 | 3,551 | 0.001651 | 0.001825 | 0.248792 |
| 128 × 128 | 13,109 | 0.017700 | 0.017465 | 0.310293 |
| 256 × 256 | 45,017 | 0.059316 | 0.060992 | 0.378414 |

Saved results from the original notebook, not newly measured. The 256 × 256 crop yielded 4,501,700 m² (450.17 ha) under the threshold-based definition. All three strategies agreed on the count. The relative ranking of the sequential variants varied between archived runs; parallelization was slower for all measured crops. This is a coursework experiment, not ground-truth validation of vegetation classification or a final thesis method.

## Project files

| Path | Contents |
|---|---|
| [notebooks/sentinel2_ndvi_complexity.ipynb](notebooks/sentinel2_ndvi_complexity.ipynb) | Original technical notebook, public copy; [open in Colab](https://colab.research.google.com/github/candido-diogo/phd-algorithm-design-and-complexity/blob/main/notebooks/sentinel2_ndvi_complexity.ipynb). |
| [docs/ndvi-complexity-presentation.pdf](docs/ndvi-complexity-presentation.pdf) | Selection from original presentation, excluding slides with external illustrative images/maps. |
| [src/ndvi_algorithms.py](src/ndvi_algorithms.py) | Original algorithm functions extracted for local verification. |
| [results/](results/) | Numerical results transcribed from the saved notebook outputs. |
| [tests/test_ndvi.py](tests/test_ndvi.py) | Supplementary offline tests using a synthetic matrix. |

```bash
python -m unittest discover -s tests -v
python -m pip install -r requirements.txt
```

The notebook retrieves public Sentinel-2 STAC data from Microsoft Planetary Computer. Internet access is necessary for the real-data experiment; dependencies are listed but original versions were not recorded. The real experiment was not rerun during portfolio curation. The registration number and old notebook outputs were removed from the public copy; a public OpenStreetMap layer replaces the original Google tile layer. The numerical CSV files preserve the archived measurements. The original code was extracted without the unused pandas import.

## Academic context

- **Institution:** University of Brasília (UnB), Brazil
- **Program:** Graduate Program in Informatics (PPGI)
- **Course:** Projeto e Complexidade de Algoritmos (PCA)
- **Course code:** PPGI2223
- **Semester:** 2026.1
- **Author:** [Diogo de Santana Candido](https://github.com/candido-diogo)

Completed doctoral coursework and study archive, maintained for educational and historical purposes. Personal notes and project materials are curated for public access; third-party books and handouts are referenced rather than duplicated.
