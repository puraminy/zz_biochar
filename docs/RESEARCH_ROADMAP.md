# Research roadmap and source audit

## Scope and staged work

1. Establish provenance for the 24 supplied systems and retain upstream files byte-for-byte.
2. Reproduce the original analysis definitions from the article and source trajectories, including adsorption-state definitions, uncertainty estimates, and statistical independence.
3. Design a publication question that extends the adsorption study (candidate: replicate sampling and adsorption free-energy/kinetic estimates across pyrolysis temperature and loading). Treat this as a proposal pending evidence, not a result.
4. Pilot one system with short, monitored runs; verify energy stability and checkpoint continuation before committing GPU time.
5. Run independent replicas and pre-register analysis, convergence criteria, and exclusions. Benchmark throughput is not scientific validation.

## Original protocol recovered from supplied files

Each BC400/600/800 × c1–c8 directory contains `eq_sys.gro`, `system.top`, `mdout.mdp`, and a GROMACS 2021.3 `topol.tpr`. The topology includes the biochar-specific `.itp/.atp`, root 2,4-D `.itp/.atp`, and local `gra_oplsaa.ff`; water is SPC. The BC400/c1 topology lists 140 biochar molecules, 12,286 SPC waters, 20 sodium ions, and 20 DCPAA (2,4-D species); c2–c8 vary counts and must be read from each topology.

BC400/c1 `mdout.mdp` says 2 fs timestep, 25,000,000 steps (50 ns), PME electrostatics, LJ-PME, 300 K V-rescale, semi-isotropic Berendsen pressure coupling, h-bond constraints, and xyz PBC. Other systems must be treated individually: step counts differ (including 50 million steps = 100 ns in the stated baseline; this differs from c1's supplied 50 ns). Never assume a single run length across systems. Source box lengths are in the final `eq_sys.gro` record; atom counts are in its second line and should be checked against `topol.tpr`.

Force field references are OPLS-AA files included in `gra_oplsaa.ff`, custom biochar parameter files, and custom 2,4-D parameters. The repository README cites the original 2,4-D adsorption paper and biochar model papers. The available files alone do not establish protonation rationale, salt mapping, initial structure generation, equilibration sequence, random seeds, replicate count, or convergence. Recover these from the paper/supplement/authors before making a reproduction claim.

## Audit limitations and scientific assumptions to resolve

- This checkout has one supplied equilibrated configuration per loading/material and no visible production trajectory or analysis scripts. Configurations are not independent replicas.
- Compiled TPRs preserve settings but do not disclose the full modeling rationale. `mdout.mdp` is preprocessor output and may reflect legacy GROMACS behavior.
- Berendsen pressure coupling does not generate a rigorous NPT ensemble; justify use for production or evaluate a validated alternative as a separate protocol.
- Adsorption concentration labels c1–c8 need mapping to physical loading/concentration and experimental units from source publication metadata.
- 2,4-D protonation/charge state, sodium counterion stoichiometry, biochar charge, finite-size effects, and surface representation require explicit checks.
- A fast run, successful TPR read, or clean exit is only an execution benchmark, not evidence of equilibration, convergence, or reproduction.

## Storage policy estimate

Estimate from the actual TPR atom count and output cadence before production. Uncompressed coordinates are approximately 12 bytes/atom/frame (positions only; velocities add another 12); compressed XTC depends on precision and system geometry and should be measured in a short pilot. The supplied c1 GRO has 63,838 atoms: one uncompressed coordinate frame is about 0.73 MiB; 10,000 frames are about 7.3 GiB before velocities/metadata. Prefer compressed XTC at a scientifically justified cadence plus energy/log/checkpoint files; retain full-resolution output only for short validation windows. Do not alter source MDPs or TPRs for this estimate.

## Benchmark operation and continuation

Use `python3 tools/benchmark.py configs/benchmark.example.yaml` only for an explicitly bounded benchmark. Each invocation gets a unique directory, captures a manifest and attempts MLflow registration. Docker mounts source read-only and output separately. On interruption, the manifest status is `interrupted`; preserve checkpoint and output files. To resume, copy or continue within that run directory and invoke GROMACS with the matching TPR and `-cpi run.cpt -append`, after verifying checkpoint/TPR compatibility and available disk space. Do not restart from coordinates when exact continuation is intended. The runner is a benchmark helper, not a production campaign manager; inspect command/effective log and MLflow metadata before extending it.

## Automated inventory

The container-side extractor writes structured source values and derived values to `results/inventory.csv` and `results/inventory.json`. Fields marked `*_source` are read from source files; `*_calculated` values are arithmetic from those fields. Missing metadata remains null/unresolved. Exact extraction command: `tools/run-container.sh inventory`.
