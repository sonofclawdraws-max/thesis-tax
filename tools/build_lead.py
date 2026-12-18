# Kept for old habits: this now runs the full build (lead page, provenance ledger, free-site check).
import os, runpy
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build.py'), run_name='__main__')
