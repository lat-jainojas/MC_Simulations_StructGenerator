# Aerodynamic Coefficients Monte Carlo Simulation

A comprehensive tool for generating Monte Carlo samples of aerodynamic coefficients for aircraft simulation and analysis.

## Features

- **C++ Struct Definition**: Complete aerodynamic coefficients struct compatible with C++ applications
- **Interactive GUI**: User-friendly interface for configuring coefficient parameters
- **Monte Carlo Simulation**: Generate thousands of coefficient samples with various probability distributions
- **Statistical Analysis**: Automatic generation of statistical summaries
- **CSV Export**: Export results in CSV format for further analysis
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

The tool organizes aerodynamic coefficients into logical groups:

- **Basic Properties**: Wing geometry and basic parameters
- **Lift Coefficients**: Lift-related aerodynamic derivatives
- **Drag Coefficients**: Drag-related aerodynamic derivatives
- **Side Force**: Lateral force coefficients
- **Rolling Moment**: Roll moment coefficients
- **Pitching Moment**: Pitch moment coefficients
- **Yawing Moment**: Yaw moment coefficients
- **Control Limits**: Maximum control surface deflections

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

## C++ Integration

The `aerodynamic_coefficients.h` file provides a C++ struct that matches the Python data structure, enabling easy integration with C++ simulation codes.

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
