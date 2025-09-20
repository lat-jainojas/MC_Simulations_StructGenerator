import numpy as np
import pandas as pd
from typing import List, Dict, Optional, Callable
from coefficient_models import AerodynamicCoefficientSet
import time


class MonteCarloProgress:
    """Progress tracking for Monte Carlo simulation."""
    
    def __init__(self, total_samples: int):
        self.total_samples = total_samples
        self.completed_samples = 0
        self.start_time = time.time()
        self.callbacks: List[Callable[[int, int, float], None]] = []
    
    def add_callback(self, callback: Callable[[int, int, float], None]):
        """Add a progress callback function."""
        self.callbacks.append(callback)
    
    def update(self, completed: int):
        """Update progress and notify callbacks."""
        self.completed_samples = completed
        elapsed_time = time.time() - self.start_time
        
        for callback in self.callbacks:
            callback(completed, self.total_samples, elapsed_time)


class MonteCarloSimulator:
    """Monte Carlo simulation engine for aerodynamic coefficients."""
    
    def __init__(self, coefficient_set: AerodynamicCoefficientSet, seed: Optional[int] = None):
        """Initialize the simulator with a coefficient set."""
        self.coefficient_set = coefficient_set
        self.random_state = np.random.RandomState(seed)
        
    def generate_samples(self, 
                        num_samples: int, 
                        progress: Optional[MonteCarloProgress] = None,
                        batch_size: int = 1000) -> pd.DataFrame:
        """
        Generate Monte Carlo samples.
        
        Args:
            num_samples: Number of samples to generate
            progress: Optional progress tracker
            batch_size: Number of samples to generate in each batch
            
        Returns:
            DataFrame with generated samples
        """
        samples = []
        
        # Generate samples in batches for better memory management and progress updates
        for batch_start in range(0, num_samples, batch_size):
            batch_end = min(batch_start + batch_size, num_samples)
            batch_samples = []
            
            for i in range(batch_start, batch_end):
                sample = self.coefficient_set.generate_sample_set(self.random_state)
                sample['sample_id'] = i + 1
                batch_samples.append(sample)
                
                # Update progress periodically
                if progress and (i + 1) % 100 == 0:
                    progress.update(i + 1)
            
            samples.extend(batch_samples)
        
        # Final progress update
        if progress:
            progress.update(num_samples)
        
        # Convert to DataFrame
        df = pd.DataFrame(samples)
        
        # Reorder columns to put sample_id first
        cols = ['sample_id'] + [col for col in df.columns if col != 'sample_id']
        df = df[cols]
        
        return df
    
    def generate_statistics(self, samples_df: pd.DataFrame) -> pd.DataFrame:
        """Generate statistical summary of the samples."""
        # Exclude sample_id from statistics
        numeric_cols = [col for col in samples_df.columns if col != 'sample_id']
        
        stats = samples_df[numeric_cols].describe()
        
        # Add additional statistics
        stats.loc['variance'] = samples_df[numeric_cols].var()
        stats.loc['skewness'] = samples_df[numeric_cols].skew()
        stats.loc['kurtosis'] = samples_df[numeric_cols].kurtosis()
        
        return stats.round(6)
    
    def validate_samples(self, samples_df: pd.DataFrame) -> Dict[str, List[str]]:
        """Validate generated samples against coefficient constraints."""
        validation_results = {'warnings': [], 'errors': []}
        
        for name, config in self.coefficient_set.coefficients.items():
            if name not in samples_df.columns:
                validation_results['errors'].append(f"Missing coefficient: {name}")
                continue
                
            values = samples_df[name]
            
            # Check bounds
            if config.min_value is not None:
                violations = (values < config.min_value).sum()
                if violations > 0:
                    validation_results['warnings'].append(
                        f"{name}: {violations} samples below minimum ({config.min_value})"
                    )
            
            if config.max_value is not None:
                violations = (values > config.max_value).sum()
                if violations > 0:
                    validation_results['warnings'].append(
                        f"{name}: {violations} samples above maximum ({config.max_value})"
                    )
        
        return validation_results
