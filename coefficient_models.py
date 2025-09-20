from dataclasses import dataclass
from typing import Optional, Dict, Any
import numpy as np
from enum import Enum


class DistributionType(Enum):
    NORMAL = "normal"
    UNIFORM = "uniform"
    TRIANGULAR = "triangular"


@dataclass
class CoefficientConfig:
    """Configuration for a single aerodynamic coefficient."""
    name: str
    default_value: float
    variance: float = 0.0
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    distribution_type: DistributionType = DistributionType.NORMAL
    description: str = ""
    
    def __post_init__(self):
        """Validate the configuration after initialization."""
        if self.variance < 0:
            raise ValueError(f"Variance for {self.name} cannot be negative")
        
        if self.min_value is not None and self.max_value is not None:
            if self.min_value >= self.max_value:
                raise ValueError(f"Min value must be less than max value for {self.name}")
    
    def generate_sample(self, random_state: Optional[np.random.RandomState] = None) -> float:
        """Generate a random sample based on the coefficient configuration."""
        rng = random_state or np.random.RandomState()
        
        if self.distribution_type == DistributionType.NORMAL:
            sample = rng.normal(self.default_value, np.sqrt(self.variance))
        elif self.distribution_type == DistributionType.UNIFORM:
            if self.min_value is None or self.max_value is None:
                # Use default_value ± 3*std as bounds if not specified
                std = np.sqrt(self.variance)
                min_val = self.default_value - 3 * std
                max_val = self.default_value + 3 * std
            else:
                min_val, max_val = self.min_value, self.max_value
            sample = rng.uniform(min_val, max_val)
        elif self.distribution_type == DistributionType.TRIANGULAR:
            if self.min_value is None or self.max_value is None:
                std = np.sqrt(self.variance)
                min_val = self.default_value - 3 * std
                max_val = self.default_value + 3 * std
            else:
                min_val, max_val = self.min_value, self.max_value
            sample = rng.triangular(min_val, self.default_value, max_val)
        else:
            raise ValueError(f"Unsupported distribution type: {self.distribution_type}")
        
        # Apply bounds if specified
        if self.min_value is not None:
            sample = max(sample, self.min_value)
        if self.max_value is not None:
            sample = min(sample, self.max_value)
            
        return float(sample)


class AerodynamicCoefficientSet:
    """Manages a complete set of unified aerodynamic model coefficients."""
    
    # Default coefficient definitions with descriptions - UNIFIED MODEL ONLY
    DEFAULT_COEFFICIENTS = {
        # Basic aircraft parameters
        's': CoefficientConfig('s', 0.9, description='Wing area (m²)'),
        'b': CoefficientConfig('b', 3.0, description='Wing span (m)'),
        'c': CoefficientConfig('c', 0.3, description='Mean aerodynamic chord (m)'),
        'mcoeff': CoefficientConfig('mcoeff', 50.0, description='Mass coefficient'),
        'oswald': CoefficientConfig('oswald', 0.9, description='Oswald efficiency factor'),
        'alpha_stall': CoefficientConfig('alpha_stall', 0.4712, description='Stall angle of attack (rad)'),
        
        # Control limits
        'deltaa_max': CoefficientConfig('deltaa_max', 0.3491, description='Maximum aileron deflection (rad)'),
        'deltae_max': CoefficientConfig('deltae_max', 0.3491, description='Maximum elevator deflection (rad)'),
        'deltar_max': CoefficientConfig('deltar_max', 0.3491, description='Maximum rudder deflection (rad)'),
        
        # ====================================================================
        # UNIFIED AERODYNAMIC MODEL COEFFICIENTS
        # ====================================================================
        
        # CL coefficients for unified model
        'cl_base_0': CoefficientConfig('cl_base_0', 0.195343, description='Unified model: Base lift coefficient'),
        'cl_base_alpha': CoefficientConfig('cl_base_alpha', 0.111981, description='Unified model: Lift coefficient due to alpha'),
        'cl_deltae': CoefficientConfig('cl_deltae', 0.015900, description='Unified model: Lift coefficient due to elevator'),
        'cl_deltaf': CoefficientConfig('cl_deltaf', 0.009675, description='Unified model: Lift coefficient due to flaps'),
        'cl_deltaa_L': CoefficientConfig('cl_deltaa_L', 0.006162, description='Unified model: Lift coefficient due to left aileron'),
        'cl_deltaa_R': CoefficientConfig('cl_deltaa_R', 0.006168, description='Unified model: Lift coefficient due to right aileron'),
        'cl_cmu': CoefficientConfig('cl_cmu', 2.252691, description='Unified model: Lift coefficient due to propulsion'),
        'cl_alpha_cmu': CoefficientConfig('cl_alpha_cmu', 0.031598, description='Unified model: Lift coefficient alpha-propulsion interaction'),
        
        # CD coefficients for unified model
        'cd_base_0': CoefficientConfig('cd_base_0', 0.071087, description='Unified model: Base drag coefficient'),
        'cd_deltae': CoefficientConfig('cd_deltae', 0.000139, description='Unified model: Drag coefficient due to elevator'),
        'cd_deltaf': CoefficientConfig('cd_deltaf', 0.005921, description='Unified model: Drag coefficient due to flaps'),
        'cd_deltaa_L': CoefficientConfig('cd_deltaa_L', 0.001166, description='Unified model: Drag coefficient due to left aileron'),
        'cd_deltaa_R': CoefficientConfig('cd_deltaa_R', 0.003391, description='Unified model: Drag coefficient due to right aileron'),
        'cd_cmu': CoefficientConfig('cd_cmu', 1.273205, description='Unified model: Drag coefficient due to propulsion'),
        'cd_alpha_cmu': CoefficientConfig('cd_alpha_cmu', 0.064856, description='Unified model: Drag coefficient alpha-propulsion interaction'),
        'cd_k_base': CoefficientConfig('cd_k_base', 0.046, description='Unified model: Base induced drag factor'),
        'cd_k_controls': CoefficientConfig('cd_k_controls', 0.01/120.0, description='Unified model: Controls induced drag factor'),
        
        # CM coefficients for unified model
        'cm_base_0': CoefficientConfig('cm_base_0', 0.340124, description='Unified model: Base pitching moment coefficient'),
        'cm_base_alpha': CoefficientConfig('cm_base_alpha', -0.035189, description='Unified model: Pitching moment coefficient due to alpha'),
        'cm_deltae': CoefficientConfig('cm_deltae', -0.077253, description='Unified model: Pitching moment coefficient due to elevator'),
        'cm_deltaf': CoefficientConfig('cm_deltaf', 0.008949, description='Unified model: Pitching moment coefficient due to flaps'),
        'cm_deltaa_L': CoefficientConfig('cm_deltaa_L', 0.001488, description='Unified model: Pitching moment coefficient due to left aileron'),
        'cm_deltaa_R': CoefficientConfig('cm_deltaa_R', 0.000651, description='Unified model: Pitching moment coefficient due to right aileron'),
        'cm_cmu': CoefficientConfig('cm_cmu', 0.603072, description='Unified model: Pitching moment coefficient due to propulsion'),
        'cm_alpha_cmu': CoefficientConfig('cm_alpha_cmu', 0.079124, description='Unified model: Pitching moment alpha-propulsion interaction'),
        'cm_alpha_deltae': CoefficientConfig('cm_alpha_deltae', -0.000863, description='Unified model: Pitching moment alpha-elevator interaction'),
        'cm_post_stall_0': CoefficientConfig('cm_post_stall_0', -0.343986, description='Unified model: Post-stall pitching moment base'),
        'cm_post_stall_cl': CoefficientConfig('cm_post_stall_cl', -1.359063, description='Unified model: Post-stall pitching moment due to CL'),
    }
    
    def __init__(self):
        """Initialize with default coefficient configurations."""
        self.coefficients: Dict[str, CoefficientConfig] = self.DEFAULT_COEFFICIENTS.copy()
    
    def update_coefficient(self, name: str, config: CoefficientConfig):
        """Update a coefficient configuration."""
        if name not in self.coefficients:
            raise ValueError(f"Unknown coefficient: {name}")
        self.coefficients[name] = config
    
    def get_coefficient_names(self):
        """Get list of all coefficient names."""
        return list(self.coefficients.keys())
    
    def generate_sample_set(self, random_state: Optional[np.random.RandomState] = None) -> Dict[str, float]:
        """Generate a complete sample set of all coefficients."""
        return {
            name: config.generate_sample(random_state)
            for name, config in self.coefficients.items()
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            name: {
                'default_value': config.default_value,
                'variance': config.variance,
                'min_value': config.min_value,
                'max_value': config.max_value,
                'distribution_type': config.distribution_type.value,
                'description': config.description
            }
            for name, config in self.coefficients.items()
        }