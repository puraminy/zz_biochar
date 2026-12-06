# Preliminary execution observations

These are historical, preliminary observations supplied with the research environment. They are not controlled completed benchmark runs and do not establish scientific reproduction:

| Device path | Observation | Status |
|---|---:|---|
| GPU | 27.700 ns/day | 5000-step preliminary timing |
| CPU | 3.715 ns/day | interrupted near 3300 steps |

The resulting approximate 7.46× ratio compares a completed short GPU timing with an interrupted CPU estimate and should not be reported as a controlled speedup. Run the new 4/6/8-thread GPU matrix under the same conditions before drawing performance conclusions. LJ-PME requires CPU PME in this setup; GROMACS may tune PME load automatically at runtime, which the runner records from effective runtime output.
