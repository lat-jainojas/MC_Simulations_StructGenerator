#!/usr/bin/env python3
"""
Aerodynamic Coefficients Monte Carlo Simulation

A comprehensive tool for generating Monte Carlo samples of aerodynamic coefficients
for aircraft simulation and analysis.

Author: Generated for Monte Carlo Simulations Project
"""

from gui import MonteCarloGUI
import sys
import traceback


def main():
    """Main entry point for the application."""
    try:
        # Create and run the GUI application
        app = MonteCarloGUI()
        app.run()
        
    except Exception as e:
        print(f"Error starting application: {e}")
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
