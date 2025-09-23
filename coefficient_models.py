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
    """Manages a complete set of ArduPilot SITL aerodynamic coefficients."""
    
    # Default coefficient definitions with descriptions - ARDUPILOT SITL NATIVE FORMAT
    DEFAULT_COEFFICIENTS = {
        # ====================================================================
        # GEOMETRY PARAMETERS
        # ====================================================================
        's': CoefficientConfig('s', 0.45, description='Wing area (m²)'),
        'b': CoefficientConfig('b', 1.88, description='Wing span (m)'),
        'c': CoefficientConfig('c', 0.24, description='Mean aerodynamic chord (m)'),
        
        # ====================================================================
        # LIFT COEFFICIENTS
        # ====================================================================
        'c_lift_0': CoefficientConfig('c_lift_0', 0.56, description='Base lift coefficient'),
        'c_lift_deltae': CoefficientConfig('c_lift_deltae', 0.0, description='Lift coefficient due to elevator deflection'),
        'c_lift_a': CoefficientConfig('c_lift_a', 6.9, description='Lift coefficient due to angle of attack'),
        'c_lift_q': CoefficientConfig('c_lift_q', 0.0, description='Lift coefficient due to pitch rate'),
        
        # ====================================================================
        # ADDITIONAL PARAMETERS
        # ====================================================================
        'mcoeff': CoefficientConfig('mcoeff', 50.0, description='Mass coefficient'),
        'oswald': CoefficientConfig('oswald', 0.9, description='Oswald efficiency factor'),
        'alpha_stall': CoefficientConfig('alpha_stall', 0.4712, description='Stall angle of attack (rad)'),
        
        # ====================================================================
        # DRAG COEFFICIENTS
        # ====================================================================
        'c_drag_0': CoefficientConfig('c_drag_0', 0.03, description='Base drag coefficient'),
        'c_drag_q': CoefficientConfig('c_drag_q', 0.0, description='Drag coefficient due to pitch rate'),
        'c_drag_deltae': CoefficientConfig('c_drag_deltae', 0.0, description='Drag coefficient due to elevator deflection'),
        'c_drag_p': CoefficientConfig('c_drag_p', 0.1, description='Drag coefficient due to roll rate'),
        'c_drag_a': CoefficientConfig('c_drag_a', 0.30, description='Drag coefficient due to angle of attack'),
        
        # ====================================================================
        # SIDE FORCE COEFFICIENTS
        # ====================================================================
        'c_y_0': CoefficientConfig('c_y_0', 0.0, description='Base side force coefficient'),
        'c_y_b': CoefficientConfig('c_y_b', -0.98, description='Side force coefficient due to sideslip angle'),
        'c_y_p': CoefficientConfig('c_y_p', 0.0, description='Side force coefficient due to roll rate'),
        'c_y_r': CoefficientConfig('c_y_r', 0.0, description='Side force coefficient due to yaw rate'),
        'c_y_deltaa': CoefficientConfig('c_y_deltaa', 0.0, description='Side force coefficient due to aileron deflection'),
        'c_y_deltar': CoefficientConfig('c_y_deltar', -0.2, description='Side force coefficient due to rudder deflection'),
        
        # ====================================================================
        # ROLL MOMENT COEFFICIENTS
        # ====================================================================
        'c_l_0': CoefficientConfig('c_l_0', 0.0, description='Base roll moment coefficient'),
        'c_l_p': CoefficientConfig('c_l_p', -1.0, description='Roll moment coefficient due to roll rate'),
        'c_l_b': CoefficientConfig('c_l_b', -0.12, description='Roll moment coefficient due to sideslip angle'),
        'c_l_r': CoefficientConfig('c_l_r', 0.14, description='Roll moment coefficient due to yaw rate'),
        'c_l_deltaa': CoefficientConfig('c_l_deltaa', 0.25, description='Roll moment coefficient due to aileron deflection'),
        'c_l_deltar': CoefficientConfig('c_l_deltar', -0.037, description='Roll moment coefficient due to rudder deflection'),
        
        # ====================================================================
        # PITCH MOMENT COEFFICIENTS
        # ====================================================================
        'c_m_0': CoefficientConfig('c_m_0', 0.045, description='Base pitch moment coefficient'),
        'c_m_a': CoefficientConfig('c_m_a', -0.7, description='Pitch moment coefficient due to angle of attack'),
        'c_m_q': CoefficientConfig('c_m_q', -20.0, description='Pitch moment coefficient due to pitch rate'),
        'c_m_deltae': CoefficientConfig('c_m_deltae', 1.0, description='Pitch moment coefficient due to elevator deflection'),
        
        # ====================================================================
        # YAW MOMENT COEFFICIENTS
        # ====================================================================
        'c_n_0': CoefficientConfig('c_n_0', 0.0, description='Base yaw moment coefficient'),
        'c_n_b': CoefficientConfig('c_n_b', 0.25, description='Yaw moment coefficient due to sideslip angle'),
        'c_n_p': CoefficientConfig('c_n_p', 0.022, description='Yaw moment coefficient due to roll rate'),
        'c_n_r': CoefficientConfig('c_n_r', -1.0, description='Yaw moment coefficient due to yaw rate'),
        'c_n_deltaa': CoefficientConfig('c_n_deltaa', 0.0, description='Yaw moment coefficient due to aileron deflection'),
        'c_n_deltar': CoefficientConfig('c_n_deltar', 0.1, description='Yaw moment coefficient due to rudder deflection'),
        
        # ====================================================================
        # CONTROL SURFACE LIMITS
        # ====================================================================
        'deltaa_max': CoefficientConfig('deltaa_max', 0.3491, description='Maximum aileron deflection (rad)'),
        'deltae_max': CoefficientConfig('deltae_max', 0.3491, description='Maximum elevator deflection (rad)'),
        'deltar_max': CoefficientConfig('deltar_max', 0.3491, description='Maximum rudder deflection (rad)'),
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