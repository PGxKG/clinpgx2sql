import os
import sys

__author__ = "Pierre Monnin"

# Makes the packages in src/ (importers, parsers) importable from the tests
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
