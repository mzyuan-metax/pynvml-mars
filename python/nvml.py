"""nvml — alias module for the pynvml Mars adaptation.

Some code paths import ``nvml`` instead of ``pynvml``; this alias re-exports
the full pynvml surface (pynvml-mars).
"""

from pynvml import *  # noqa: F401,F403
from pynvml import __version__, __pynvml_mars_backend_version__  # noqa: F401
