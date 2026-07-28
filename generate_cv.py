#!/usr/bin/env python3
"""
ATS-Optimized CV Generator for V. Sai Kavshik
Uses embedded Calibri TrueType font -- renders on every PDF viewer.
Output: Printable Printable Latest VSaiKavshik_ATS_Polished_CV.pdf
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from applications.cv_template import build_master_cv, MASTER_CV

OUT = MASTER_CV


def build():
    build_master_cv(OUT)
    print("CV generated: " + str(OUT))


if __name__ == "__main__":
    build()
