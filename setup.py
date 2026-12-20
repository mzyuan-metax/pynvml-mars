"""Build script for pynvml-mars (pure-Python wheel).

Wheel layout:
- top-level modules: pynvml.py (drop-in for nvidia-ml-py), nvml.py (alias)
- package: pynvml_mars (backend bridge + vendored pyhtsml)

Version: <upstream-api-version>+<mars-version-identifier>, where the mars
identifier is pynvml<api-version>.hpcc<SDK-version> (dots in the local
segment: wheel filename fields forbid '-').
"""

import os

from setuptools import setup

API_VERSION = "13.620.70"  # nvidia-ml-py API contract version
SDK_VERSION = os.environ.get("MARS_SDK_VERSION", "3.10.2.6")
LOCAL_VERSION = f"pynvml{API_VERSION}.hpcc{SDK_VERSION}"

setup(
    name="pynvml-mars",
    version=f"{API_VERSION}+{LOCAL_VERSION}",
    description="pynvml (NVIDIA Management Library Python bindings) adaptation "
                "for the Mars HTHPCC platform, backed by the Mars management "
                "library (libhtsml via pyhtsml).",
    long_description=open("README.md").read() if os.path.exists("README.md") else "",
    long_description_content_type="text/markdown",
    py_modules=["pynvml", "nvml"],
    packages=["pynvml_mars", "pynvml_mars._vendor", "pynvml_mars._vendor.pyhtsml"],
    package_dir={"": "python"},
    python_requires=">=3.8",
    license="BSD-3-Clause",
    classifiers=[
        "Operating System :: POSIX :: Linux",
        "Programming Language :: Python :: 3",
        "Topic :: System :: Hardware",
    ],
)
