# Final report sources

LaTeX sources of the final report (IEEE format, Spanish). The compiled PDF is [`docs/reports/03_signal_conditioner_report_es.pdf`](../docs/reports/03_signal_conditioner_report_es.pdf).

| File | Contents |
| --- | --- |
| `informe_final.tex` | Report text (IEEEtran, journal) |
| `datos.tex` | Every number taken from data, as LaTeX macros. Generated; do not edit |
| `figuras_informe.py` | Writes `figuras/fig_*.pdf` and `datos.tex` from `data/` and `simulation/conditioner/` |
| `figuras/` | Figures, schematics and photos used by the report |

```bash
python figuras_informe.py                    # report figures and datos.tex (runs LTspice twice)
python figuras_informe.py --en ../docs/img   # the same plots with English labels, for the README
tectonic informe_final.tex                   # or pdflatex
```

The schematics in `figuras/armado_*.png` come from `REPORT=1 python ../hardware/esquemas_armado.py figuras` (the assembly-guide drawings without breadboard hole numbers).

`tests/test_report_numbers.py` recomputes the numbers of `datos.tex` from the raw files with the standard library only; it runs in CI.
