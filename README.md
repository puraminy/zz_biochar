# Molecular Dynamics Structures and Data for 2,4-D Adsorption on Biochars Study

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.17990327.svg)](https://doi.org/10.5281/zenodo.17990327)


Data for the paper titled "*Unravelling 2,4-D – biochar interactions by molecular dynamics: adsorption modes and surface functionalities*" by Rosie Wood, Ondřej Mašek, and Valentina Erastova. Biomass and Bioenergy 210 (2026): 109080 [10.1016/j.biombioe.2026.109080](https://doi.org/10.1016/j.biombioe.2026.109080).


The data is organised as follows:
- Each directory contains data for a specific biochar -- `BC400`, `BC600`, and `BC800`.
- The sub-directories withing biochar directory correspond to given concentrations -- `c1`, `c2`, ... `c8`.
- Within these subdirectories the following files are given:
  - `eq_sys.gro` -- equilibrated biochar + 2,4-D + water system;
  - `system.topol` --  topology file for the given system;
  - `mdout.mdp` and `topol.tpr` -- compiled files for production run.
- We also provide:
  - include topology files (`.itp`) and atom type files (`.atp`) for biochars within biochar directory and for 2,4-D within main directory;
  - `gra_oplsaa.ff` -- an OPLS-AA folder within main directory.
  - These files are linked within the `system.top` of all systems.

The details on constructing and validating biochar models used in this work can be found in: 
- Rosie Wood, Ondřej Mašek, and Valentina Erastova. "Developing realistic molecular models of biochars." Cell Reports Physical Science 5.7 (2024). [doi.org/10.1016/j.xcrp.2024.102037](https://doi.org/10.1016/j.xcrp.2024.102037); and
- downloaded from [github.com/Erastova-group/Biochar_MolecularModels](https://github.com/Erastova-group/Biochar_MolecularModels).


Any questions, please open an issue or email valentina.erastova@ed.ac.uk


------

If you use our models **please cite** our work:

1. Wood R, Mašek O & Erastova V. *Unravelling 2,4-D – biochar interactions by molecular dynamics: adsorption modes and surface functionalities.* Biomas and Bioenergy 210, 109080 (2025). DOI: [10.1016/j.biombioe.2026.109080](https://doi.org/10.1016/j.biombioe.2026.109080)

2. Wood R, Mašek O & Erastova V. *Developing a molecular-level understanding of biochar materials using public characterization data.* Cell Reports Physical Science 5(7), 102036 (2024). DOI: [10.1016/j.xcrp.2024.102036](https://doi.org/10.1016/j.xcrp.2024.102036)

3. Wood R, Mašek O & Erastova V. *Developing realistic molecular models of biochars.* Cell Reports Physical Science 5(7), 102037 (2024). DOI: [10.1016/j.xcrp.2024.102037](https://doi.org/10.1016/j.xcrp.2024.102037)


If you would like **to build your own biochar model** -- please follow our [Biochar Tutorials](https://github.com/Erastova-group/Biochar_Tutorials)

## Benchmark preparation

See [the research roadmap and source audit](docs/RESEARCH_ROADMAP.md). A bounded Docker benchmark configuration is provided at `configs/benchmark.example.yaml`; run with `python3 tools/benchmark.py configs/benchmark.example.yaml`. This helper does not establish scientific reproduction. Benchmark outputs are ignored by Git. Source-level checks: `python3 -m unittest discover -s tests`.

The lightweight host launcher runs the existing image as the current host UID/GID, mounts repository inputs read-only and `results/` separately as writable, and joins the existing MLflow network. Exact manual commands:

```bash
tools/run-container.sh inventory
tools/run-container.sh benchmark configs/bc400-c1-gpu-4threads.yaml
tools/run-container.sh benchmark configs/bc400-c1-gpu-6threads.yaml
tools/run-container.sh benchmark configs/bc400-c1-gpu-8threads.yaml
```
