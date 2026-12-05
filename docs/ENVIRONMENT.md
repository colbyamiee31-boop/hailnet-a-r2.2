# Environment

Use Python 3.11 or later: file-identity utilities use `hashlib.file_digest`. The inherited scientific dependency declaration is NumPy 2.4.6, SciPy 1.17.1 and openpyxl 3.1.5, pinned in `requirements.txt`. NumPy and SciPy versions also appear in the archived sensitivity metadata. HiGHS is accessed through `scipy.optimize.linprog`; a separate HiGHS executable is not required by these programs.

The scientific programs import these three libraries and Python standard-library modules. The retained formula/statistical postprocessors and their I/O/output helpers require only Python's standard library. Scientific modules are imported only when a scientific entry point is actually executed.

Create an isolated virtual environment and install `requirements.txt`. Choose a Python version supported by those pins; wheel availability is platform dependent. The complete historical Python patch version, BLAS build, bundled HiGHS build and transitive lock are not recorded. Accordingly, the pins describe the inherited dependencies rather than a fully reconstructed historical environment. No conda `environment.yml` is supplied without evidence for such an environment.

`ENVIRONMENT_EVIDENCE.json` distinguishes recorded facts from the remaining historical environment fields. The candidate's validation exercises byte integrity and file-only postprocessing; a fresh scientific run in a newly installed environment is a separate reproduction step.
