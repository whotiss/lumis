# Colab run copies

These are the notebooks exactly as they were run in Google Colab (Drive: `Colab Notebooks`), downloaded on
21 Dec 2026, with their saved text output: training logs, accuracies, calibration numbers and the decisions printed
at each step. The notebooks one folder up (`ml/`) are the cleaned source of the same steps.

What was changed in these copies:

- **Pictures and HTML output removed.** Some cells displayed dataset images (DermNet, SCIN) and charts. DermNet
  images may not be redistributed, so every picture output was taken out; text output was kept. The charts that
  matter are in the report.
- **Colab account metadata removed** (cell timings and the notebook's Colab provenance block).

Differences from the source in `ml/`, all small:

| Notebook | Run copy | Source in `ml/` |
|---|---|---|
| 02, 06, 08, 11 | stop with `SystemExit` | stop with `RuntimeError` (later tidy-up) |
| 06 | the list of removed image numbers actually used | empty `REMOVE` placeholder |
| 13 | stops if v2 is not accepted | also writes `acceptance.json` |
| 15 | `PART = 'test'` (the last run, on the test set) | `PART = 'validation'` |
| 16 | `BACKBONES = ['medsiglip']` (the last run) | both encoders |

`14_final_test_v2.ipynb` has no run copy: model v2 was rejected on validation (notebook 13), so its one-time test
was never run.
