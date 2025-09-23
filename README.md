# ArduPilot SITL Aerodynamic Coefficients Monte Carlo Simulation

A comprehensive tool for generating Monte Carlo samples of aerodynamic coefficients compatible with ArduPilot SITL for aircraft simulation and analysis.

## Features

- **ArduPilot SITL Compatibility**: Native coefficient format matching ArduPilot SITL SIM_Plane structure
- **C++ Struct Definition**: Complete aerodynamic coefficients struct compatible with ArduPilot and C++ applications
- **Interactive GUI**: User-friendly interface for configuring coefficient parameters
- **Monte Carlo Simulation**: Generate thousands of coefficient samples with various probability distributions
- **Statistical Analysis**: Automatic generation of statistical summaries
- **CSV Export**: Export results in CSV format for direct use with ArduPilot flight testing
- **Configuration Management**: Save and load coefficient configurations
- **Progress Tracking**: Real-time progress updates during simulation

## Installation

1. Ensure you have Python 3.7+ installed
2. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the application:
   ```bash
   python main.py
   ```

2. Configure aerodynamic coefficients:
   - Set default values for each coefficient
   - Specify variance for Monte Carlo sampling
   - Set minimum and maximum bounds (optional)
   - Choose probability distribution type

3. Set simulation parameters:
   - Number of samples to generate
   - Random seed (optional, for reproducibility)
   - Output directory

4. Run the simulation and export results

## Coefficient Categories

The tool organizes aerodynamic coefficients into logical groups matching ArduPilot SITL structure:

- **Geometry Parameters**: Wing area, span, and chord (s, b, c)
- **Lift Coefficients**: Lift-related aerodynamic derivatives (c_lift_*)
- **Additional Parameters**: Mass coefficient, Oswald factor, stall angle
- **Drag Coefficients**: Drag-related aerodynamic derivatives (c_drag_*)
- **Side Force Coefficients**: Lateral force coefficients (c_y_*)
- **Roll Moment Coefficients**: Roll moment coefficients (c_l_*)
- **Pitch Moment Coefficients**: Pitch moment coefficients (c_m_*)
- **Yaw Moment Coefficients**: Yaw moment coefficients (c_n_*)
- **Control Surface Limits**: Maximum control surface deflections

## File Structure

- `main.py`: Application entry point
- `gui.py`: GUI implementation using tkinter
- `coefficient_models.py`: Data models for coefficients
- `monte_carlo_simulator.py`: Monte Carlo simulation engine
- `csv_exporter.py`: CSV export functionality
- `aerodynamic_coefficients.h`: C++ struct definition

## Output Files

The simulation generates:
- CSV file with all generated samples
- CSV file with statistical summary
- JSON metadata file with simulation parameters

## ArduPilot SITL Integration

The `aerodynamic_coefficients.h` file provides a C++ struct that matches the ArduPilot SITL coefficient structure, enabling direct integration with ArduPilot flight testing and simulation workflows.

## Example Usage

1. **Basic Simulation**: Use default values with small variances to generate realistic coefficient variations
2. **Sensitivity Analysis**: Set larger variances for specific coefficients to study their impact
3. **Monte Carlo Analysis**: Generate thousands of samples for statistical analysis of aircraft performance

## Technical Details

### Probability Distributions
- **Normal**: Standard Gaussian distribution around the default value
- **Uniform**: Uniform distribution between specified min/max bounds
- **Triangular**: Triangular distribution with mode at the default value

### Export Format
The CSV output includes:
- `sample_id`: Unique identifier for each sample
- All aerodynamic coefficients as separate columns
- Floating-point precision to 6 decimal places

### Performance
- Optimized for large sample sizes (tested up to 1M samples)
- Progress tracking with estimated completion time
- Batch processing for memory efficiency
