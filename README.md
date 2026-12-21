# NYT Pips Solver — Gauss-Jordan Elimination

This project implements a solver for the New York Times Pips puzzle using backtracking and Gauss-Jordan elimination as a constraint preprocessing method.

It was developed as part of the IF2123 Linear Algebra and Geometry course at Institut Teknologi Bandung (ITB), Semester III 2026/2027.

## About the Project

NYT Pips is a logic puzzle that requires players to place dominoes on a board while satisfying numerical and relational constraints within each region.

This project represents cell values as variables in a system of linear equations. Gauss-Jordan elimination is then applied to simplify the equations and identify additional constraints before the backtracking process begins.

Two solver variants are implemented and compared:

- **Baseline (B)** — Backtracking with original constraints and domain pruning.
- **Gauss-Jordan (G)** — Backtracking with additional constraints obtained through Reduced Row Echelon Form (RREF).

The experiment evaluates whether linear equation preprocessing can reduce the search space and improve execution time.

## Features

- Manual implementation of Gauss-Jordan elimination.
- Exact rational arithmetic using Python's `Fraction`.
- Backtracking with domain pruning and Minimum Remaining Values (MRV) heuristic.
- Automatic solution validation.
- Experimental comparison between both solver variants.
- HTML visualization of puzzle solutions.
- CSV export of experimental results.

## Project Structure

```text
.
├── data/           # Preliminary puzzle examples
├── study/          # 30 puzzles used in the experiment
├── results/        # Original experimental results
├── solver.py       # Backtracking and Gauss-Jordan implementation
├── run.py          # Experiment runner
├── archive.py      # Pips2 archive data collection
├── fetch.py        # Daily puzzle data collection from Word.tips
├── verify.py       # Experimental result verification
├── test_pips.py    # Unit tests
└── README.md
```

## Requirements

- Python 3.10 or later

All dependencies are included in the Python standard library. No additional packages are required.

## Getting Started

Open a terminal in the project directory.

### Run Unit Tests

```bash
python -m unittest -v
```

### Run Experiments

```bash
python run.py --repeat 10
```

By default, the program runs both solver variants on all 30 puzzles in the `study/` directory, with 10 measured repetitions per solver.

To specify a different output directory:

```bash
python run.py --repeat 10 --out experiment
```

### Verify Experimental Results

```bash
python verify.py
```

This command recalculates and verifies the statistics using the original experimental measurements stored in `results/`.

### Retrieve Puzzle Data (Optional)

```bash
python archive.py
```

Retrieve a specific puzzle from the archive:

```bash
python archive.py --day 18 --level easy
```

Retrieve the daily puzzle from Word.tips:

```bash
python fetch.py
```

Internet access is only required for puzzle retrieval. The existing dataset can be used entirely offline.

## Dataset

The experimental dataset consists of 30 NYT Pips puzzles collected from December 11–20, 2026.

| Difficulty | Number of Puzzles |
|------------|------------------:|
| Easy       | 10 |
| Medium     | 10 |
| Hard       | 10 |
| **Total**  | **30** |

Dataset source: [Pips2 Archive](https://pips2.com/archive)

Published solutions are excluded from the solver input.

## Experimental Results

| Metric | Baseline | Gauss-Jordan |
|--------|---------:|-------------:|
| Total backtracking nodes | 18,302 | 9,538 |
| Sum of median execution times (ms) | 1,765.97 | 1,121.65 |
| Valid solutions | 30/30 | 30/30 |

The experiment recorded a **47.89% reduction in total backtracking nodes** and a **36.49% reduction in the sum of median execution times**.

However, only 7 out of 30 puzzles were solved faster using Gauss-Jordan elimination. The additional preprocessing cost can outweigh the benefits of search space reduction, particularly on simpler puzzles.

Execution times may vary depending on the hardware and operating environment.

## Output Files

Running the experiment generates an `output30/` directory and an `output30.zip` archive containing the following files.

| File | Description |
|------|-------------|
| `results.csv` | Experimental results for each puzzle |
| `trials.csv` | Raw measurements from individual runs |
| `summary.csv` | Aggregated experimental statistics |
| `solutions.html` | Interactive browser-viewable solution layouts |
| `environment.json` | Execution environment information |

## Research Paper

**Applying Gauss-Jordan Elimination to Constraint Preprocessing in Solving the NYT Pips Puzzle**

This repository contains the implementation, dataset, and experimental results presented in the accompanying research paper.

## Author

**Rafel Dzinun Muhammad**  
13525062 — K02  
Informatics Engineering  
School of Electrical Engineering and Informatics  
Institut Teknologi Bandung

## Acknowledgments

- [NYT Pips](https://www.nytimes.com/games/pips) — Original puzzle.
- [Pips2 Archive](https://pips2.com/archive) — Experimental puzzle dataset.
- [Word.tips](https://word.tips/nyt-pips-todays-hints-answers/) — Preliminary puzzle examples.

This project was developed for academic purposes and is not affiliated with The New York Times.