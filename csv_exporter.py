import pandas as pd
import os
from datetime import datetime
from typing import Optional, Dict, Any
import json


class CSVExporter:
    """Handles exporting Monte Carlo simulation results to CSV files."""
    
    def __init__(self, output_directory: str = "simulation_results"):
        """Initialize the exporter with an output directory."""
        self.output_directory = output_directory
        self._ensure_output_directory()
    
    def _ensure_output_directory(self):
        """Create output directory if it doesn't exist."""
        os.makedirs(self.output_directory, exist_ok=True)
    
    def export_samples(self, 
                      samples_df: pd.DataFrame, 
                      filename: Optional[str] = None,
                      include_metadata: bool = True) -> str:
        """
        Export samples to CSV file.
        
        Args:
            samples_df: DataFrame containing the samples
            filename: Optional custom filename
            include_metadata: Whether to include metadata in the filename
            
        Returns:
            Path to the exported file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"aerodynamic_coefficients_mc_{timestamp}.csv"
        
        # Ensure .csv extension
        if not filename.endswith('.csv'):
            filename += '.csv'
        
        filepath = os.path.join(self.output_directory, filename)
        
        # Export to CSV
        samples_df.to_csv(filepath, index=False, float_format='%.6f')
        
        # Export metadata if requested
        if include_metadata:
            metadata_path = self._export_metadata(samples_df, filename)
            
        return filepath
    
    def _export_metadata(self, samples_df: pd.DataFrame, csv_filename: str) -> str:
        """Export metadata about the simulation."""
        metadata = {
            'export_timestamp': datetime.now().isoformat(),
            'csv_filename': csv_filename,
            'total_samples': len(samples_df),
            'coefficient_count': len([col for col in samples_df.columns if col != 'sample_id']),
            'column_names': list(samples_df.columns),
            'sample_statistics': {
                'min_sample_id': int(samples_df['sample_id'].min()),
                'max_sample_id': int(samples_df['sample_id'].max())
            }
        }
        
        # Create metadata filename
        metadata_filename = csv_filename.replace('.csv', '_metadata.json')
        metadata_path = os.path.join(self.output_directory, metadata_filename)
        
        # Export metadata
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        return metadata_path
    
    def export_statistics(self, 
                         stats_df: pd.DataFrame, 
                         filename: Optional[str] = None) -> str:
        """Export statistical summary to CSV."""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"aerodynamic_coefficients_stats_{timestamp}.csv"
        
        if not filename.endswith('.csv'):
            filename += '.csv'
        
        filepath = os.path.join(self.output_directory, filename)
        stats_df.to_csv(filepath, float_format='%.6f')
        
        return filepath
    
    def get_output_files(self) -> list:
        """Get list of all files in the output directory."""
        if not os.path.exists(self.output_directory):
            return []
        
        files = []
        for filename in os.listdir(self.output_directory):
            filepath = os.path.join(self.output_directory, filename)
            if os.path.isfile(filepath):
                files.append({
                    'filename': filename,
                    'filepath': filepath,
                    'size_bytes': os.path.getsize(filepath),
                    'modified_time': datetime.fromtimestamp(os.path.getmtime(filepath))
                })
        
        return sorted(files, key=lambda x: x['modified_time'], reverse=True)
