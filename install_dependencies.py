"""Optional pip dependency checker for SERVING TERMINAL POINTS.
Run with QGIS Python if desired; this plugin has no pip dependencies.
"""
import sys

def main():
    print("SERVING TERMINAL POINTS: no external pip packages required.")
    print("Install this plugin ZIP through QGIS Plugin Manager, not pip.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
