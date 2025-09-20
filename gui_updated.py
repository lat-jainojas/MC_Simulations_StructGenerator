import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
from typing import Dict, Optional, Callable
from coefficient_models import AerodynamicCoefficientSet, CoefficientConfig, DistributionType
from monte_carlo_simulator import MonteCarloSimulator, MonteCarloProgress
from csv_exporter import CSVExporter
import os


class CoefficientInputFrame(ttk.Frame):
    """Frame for inputting a single coefficient's parameters."""
    
    def __init__(self, parent, coefficient_name: str, config: CoefficientConfig):
        super().__init__(parent)
        self.coefficient_name = coefficient_name
        self.config = config
        
        self._create_widgets()
        self._populate_values()
    
    def _create_widgets(self):
        """Create input widgets for the coefficient."""
        # Configure grid weights for better scaling
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(3, weight=1)
        self.grid_columnconfigure(5, weight=1)
        
        # Create a frame for the coefficient info
        info_frame = ttk.Frame(self)
        info_frame.grid(row=0, column=0, columnspan=6, sticky='ew', padx=5, pady=(5, 2))
        info_frame.grid_columnconfigure(1, weight=1)
        
        # Coefficient name
        name_label = ttk.Label(info_frame, text=f"{self.coefficient_name}:", font=('Arial', 11, 'bold'))
        name_label.grid(row=0, column=0, sticky='w')
        
        # Description
        desc_label = ttk.Label(info_frame, text=self.config.description, font=('Arial', 9), foreground='gray')
        desc_label.grid(row=0, column=1, sticky='w', padx=(10, 0))
        
        # Input fields frame
        input_frame = ttk.Frame(self)
        input_frame.grid(row=1, column=0, columnspan=6, sticky='ew', padx=5, pady=2)
        input_frame.grid_columnconfigure(1, weight=1)
        input_frame.grid_columnconfigure(3, weight=1)
        input_frame.grid_columnconfigure(5, weight=1)
        
        # Default value
        ttk.Label(input_frame, text="Default:").grid(row=0, column=0, sticky='w', padx=(0, 5))
        self.default_var = tk.DoubleVar()
        self.default_entry = ttk.Entry(input_frame, textvariable=self.default_var, width=12)
        self.default_entry.grid(row=0, column=1, sticky='ew', padx=(0, 10))
        
        # Variance
        ttk.Label(input_frame, text="Variance:").grid(row=0, column=2, sticky='w', padx=(0, 5))
        self.variance_var = tk.DoubleVar()
        self.variance_entry = ttk.Entry(input_frame, textvariable=self.variance_var, width=12)
        self.variance_entry.grid(row=0, column=3, sticky='ew', padx=(0, 10))
        
        # Distribution type
        ttk.Label(input_frame, text="Distribution:").grid(row=0, column=4, sticky='w', padx=(0, 5))
        self.distribution_var = tk.StringVar()
        self.distribution_combo = ttk.Combobox(
            input_frame, 
            textvariable=self.distribution_var,
            values=[dist.value for dist in DistributionType],
            state='readonly',
            width=12
        )
        self.distribution_combo.grid(row=0, column=5, sticky='ew')
        
        # Min/Max values frame
        bounds_frame = ttk.Frame(self)
        bounds_frame.grid(row=2, column=0, columnspan=6, sticky='ew', padx=5, pady=2)
        bounds_frame.grid_columnconfigure(1, weight=1)
        bounds_frame.grid_columnconfigure(3, weight=1)
        
        # Min value
        ttk.Label(bounds_frame, text="Min:").grid(row=0, column=0, sticky='w', padx=(0, 5))
        self.min_var = tk.StringVar()
        self.min_entry = ttk.Entry(bounds_frame, textvariable=self.min_var, width=12)
        self.min_entry.grid(row=0, column=1, sticky='ew', padx=(0, 10))
        
        # Max value
        ttk.Label(bounds_frame, text="Max:").grid(row=0, column=2, sticky='w', padx=(0, 5))
        self.max_var = tk.StringVar()
        self.max_entry = ttk.Entry(bounds_frame, textvariable=self.max_var, width=12)
        self.max_entry.grid(row=0, column=3, sticky='ew')
        
        # Add helpful text for optional fields
        help_label = ttk.Label(bounds_frame, text="(Leave empty for automatic bounds)", font=('Arial', 8), foreground='gray')
        help_label.grid(row=0, column=4, sticky='w', padx=(10, 0))
        
        # Separator
        separator = ttk.Separator(self, orient='horizontal')
        separator.grid(row=3, column=0, columnspan=6, sticky='ew', pady=(8, 5))
    
    def _populate_values(self):
        """Populate widgets with current config values."""
        self.default_var.set(self.config.default_value)
        self.variance_var.set(self.config.variance)
        self.min_var.set(str(self.config.min_value) if self.config.min_value is not None else "")
        self.max_var.set(str(self.config.max_value) if self.config.max_value is not None else "")
        self.distribution_var.set(self.config.distribution_type.value)
    
    def get_config(self) -> CoefficientConfig:
        """Get the current configuration from the widgets."""
        try:
            min_val = float(self.min_var.get()) if self.min_var.get().strip() else None
            max_val = float(self.max_var.get()) if self.max_var.get().strip() else None
            
            return CoefficientConfig(
                name=self.coefficient_name,
                default_value=self.default_var.get(),
                variance=self.variance_var.get(),
                min_value=min_val,
                max_value=max_val,
                distribution_type=DistributionType(self.distribution_var.get()),
                description=self.config.description
            )
        except ValueError as e:
            raise ValueError(f"Invalid input for {self.coefficient_name}: {e}")


class ProgressWindow:
    """Window to show Monte Carlo simulation progress."""
    
    def __init__(self, parent, total_samples: int):
        self.window = tk.Toplevel(parent)
        self.window.title("Monte Carlo Simulation Progress")
        self.window.geometry("400x150")
        self.window.resizable(False, False)
        
        # Make it modal
        self.window.transient(parent)
        self.window.grab_set()
        
        self.total_samples = total_samples
        self.cancelled = False
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create progress widgets."""
        # Progress info
        self.info_label = ttk.Label(self.window, text="Initializing simulation...")
        self.info_label.pack(pady=10)
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            self.window, 
            variable=self.progress_var, 
            maximum=100,
            length=350
        )
        self.progress_bar.pack(pady=10)
        
        # Progress text
        self.progress_text = ttk.Label(self.window, text="0 / 0 samples completed")
        self.progress_text.pack(pady=5)
        
        # Cancel button
        self.cancel_button = ttk.Button(self.window, text="Cancel", command=self._cancel)
        self.cancel_button.pack(pady=10)
    
    def update_progress(self, completed: int, total: int, elapsed_time: float):
        """Update progress display."""
        if self.cancelled:
            return
            
        percentage = (completed / total) * 100 if total > 0 else 0
        self.progress_var.set(percentage)
        
        # Update text
        self.progress_text.config(text=f"{completed:,} / {total:,} samples completed")
        
        # Update info with timing
        if completed > 0:
            rate = completed / elapsed_time
            remaining_time = (total - completed) / rate if rate > 0 else 0
            self.info_label.config(
                text=f"Rate: {rate:.1f} samples/sec | Est. remaining: {remaining_time:.1f}s"
            )
        
        self.window.update()
    
    def _cancel(self):
        """Cancel the simulation."""
        self.cancelled = True
        self.window.destroy()
    
    def is_cancelled(self) -> bool:
        """Check if simulation was cancelled."""
        return self.cancelled
    
    def close(self):
        """Close the progress window."""
        if not self.cancelled:
            self.window.destroy()


class MonteCarloGUI:
    """Main GUI for Monte Carlo simulation of aerodynamic coefficients."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Aerodynamic Coefficients Monte Carlo Simulation")
        self.root.geometry("1200x800")
        
        # Make window resizable and set minimum size
        self.root.minsize(1000, 600)
        
        # Maximize window (cross-platform)
        try:
            # Windows
            self.root.state('zoomed')
        except tk.TclError:
            # macOS and Linux
            self.root.attributes('-zoomed', True)
        
        self.coefficient_set = AerodynamicCoefficientSet()
        self.coefficient_frames: Dict[str, CoefficientInputFrame] = {}
        
        # Status tracking
        self.is_simulation_ready = True
        self.last_simulation_results = None
        
        self._create_widgets()
        self._create_menu()
        
        # Initial button state update
        self._update_button_states()
        
    def _create_menu(self):
        """Create the application menu."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Export Configuration", command=self._export_config)
        file_menu.add_command(label="Import Configuration", command=self._import_config)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self._show_about)
    
    def _create_widgets(self):
        """Create the main GUI widgets."""
        # Main frame with scrollable area
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = ttk.Label(
            main_frame, 
            text="Aerodynamic Coefficients Monte Carlo Simulation", 
            font=('Arial', 16, 'bold')
        )
        title_label.pack(pady=(0, 10))
        
        # Create notebook for organized input
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Create tabs for different coefficient groups
        self._create_coefficient_tabs()
        
        # Simulation parameters frame
        sim_frame = ttk.LabelFrame(main_frame, text="Simulation Parameters", padding=10)
        sim_frame.pack(fill=tk.X, pady=10)
        
        # Number of samples
        ttk.Label(sim_frame, text="Number of Samples:").grid(row=0, column=0, sticky='w')
        self.samples_var = tk.IntVar(value=1000)
        samples_entry = ttk.Entry(sim_frame, textvariable=self.samples_var, width=10)
        samples_entry.grid(row=0, column=1, padx=10)
        
        # Random seed
        ttk.Label(sim_frame, text="Random Seed (optional):").grid(row=0, column=2, sticky='w', padx=(20, 0))
        self.seed_var = tk.StringVar()
        seed_entry = ttk.Entry(sim_frame, textvariable=self.seed_var, width=10)
        seed_entry.grid(row=0, column=3, padx=10)
        
        # Output directory
        ttk.Label(sim_frame, text="Output Directory:").grid(row=1, column=0, sticky='w', pady=(10, 0))
        self.output_dir_var = tk.StringVar(value="simulation_results")
        output_entry = ttk.Entry(sim_frame, textvariable=self.output_dir_var, width=30)
        output_entry.grid(row=1, column=1, columnspan=2, padx=10, pady=(10, 0), sticky='ew')
        
        browse_button = ttk.Button(sim_frame, text="Browse", command=self._browse_output_dir)
        browse_button.grid(row=1, column=3, padx=10, pady=(10, 0))
        
        # Status frame to show simulation status
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill=tk.X, pady=(5, 0))
        
        self.status_label = ttk.Label(status_frame, text="Ready to generate samples", 
                                     font=('Arial', 10), foreground='blue')
        self.status_label.pack(side=tk.LEFT)
        
        # Control buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        # Left side buttons
        left_buttons = ttk.Frame(button_frame)
        left_buttons.pack(side=tk.LEFT)
        
        self.reset_button = ttk.Button(left_buttons, text="Reset to Defaults", command=self._reset_defaults)
        self.reset_button.pack(side=tk.LEFT)
        
        self.validate_button = ttk.Button(left_buttons, text="Validate Inputs", command=self._validate_inputs)
        self.validate_button.pack(side=tk.LEFT, padx=10)
        
        # Right side buttons
        right_buttons = ttk.Frame(button_frame)
        right_buttons.pack(side=tk.RIGHT)
        
        # Generate samples button with enhanced styling
        self.generate_button = tk.Button(right_buttons, text="🚀 Generate Samples", 
                                       command=self._run_simulation,
                                       font=('Arial', 12, 'bold'),
                                       bg='#28a745',  # Green background
                                       fg='white',    # White text
                                       activebackground='#218838',
                                       activeforeground='white',
                                       relief='raised',
                                       borderwidth=2,
                                       padx=20,
                                       pady=8)
        self.generate_button.pack(side=tk.RIGHT)
        
        # Results indicator (initially hidden)
        self.results_frame = ttk.Frame(button_frame)
        
        self.results_label = ttk.Label(self.results_frame, text="✅ Simulation Complete!", 
                                      font=('Arial', 11, 'bold'), foreground='green')
        self.results_label.pack(side=tk.LEFT, padx=(0, 10))
        
        self.open_results_button = ttk.Button(self.results_frame, text="📁 Open Results Folder", 
                                             command=self._open_results_folder)
        self.open_results_button.pack(side=tk.LEFT)
    
    def _create_coefficient_tabs(self):
        """Create organized tabs for coefficient input."""
        # Group coefficients by category - UPDATED with unified model coefficients
        coefficient_groups = {
            "Basic Properties": ["s", "b", "c", "mcoeff", "oswald", "alpha_stall"],
            "Classical Lift": ["c_lift_0", "c_lift_deltae", "c_lift_a", "c_lift_q"],
            "Classical Drag": ["c_drag_0", "c_drag_q", "c_drag_deltae", "c_drag_p"],
            "Side Force": ["c_y_0", "c_y_b", "c_y_p", "c_y_r", "c_y_deltaa", "c_y_deltar"],
            "Rolling Moment": ["c_l_0", "c_l_p", "c_l_b", "c_l_r", "c_l_deltaa", "c_l_deltar"],
            "Pitching Moment": ["c_m_0", "c_m_a", "c_m_q", "c_m_deltae"],
            "Yawing Moment": ["c_n_0", "c_n_b", "c_n_p", "c_n_r", "c_n_deltaa", "c_n_deltar"],
            "Control Limits": ["deltaa_max", "deltae_max", "deltar_max"],
            "🆕 Unified CL Model": [
                "cl_base_0", "cl_base_alpha", "cl_deltae", "cl_deltaf", 
                "cl_deltaa_L", "cl_deltaa_R", "cl_cmu", "cl_alpha_cmu"
            ],
            "🆕 Unified CD Model": [
                "cd_base_0", "cd_deltae", "cd_deltaf", "cd_deltaa_L", "cd_deltaa_R",
                "cd_cmu", "cd_alpha_cmu", "cd_k_base", "cd_k_controls"
            ],
            "🆕 Unified CM Model": [
                "cm_base_0", "cm_base_alpha", "cm_deltae", "cm_deltaf", "cm_deltaa_L",
                "cm_deltaa_R", "cm_cmu", "cm_alpha_cmu", "cm_alpha_deltae",
                "cm_post_stall_0", "cm_post_stall_cl"
            ]
        }
        
        for group_name, coeff_names in coefficient_groups.items():
            # Create tab
            tab_frame = ttk.Frame(self.notebook)
            self.notebook.add(tab_frame, text=group_name)
            
            # Create main container for scrollable content
            container = ttk.Frame(tab_frame)
            container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            
            # Create canvas and scrollbar
            canvas = tk.Canvas(container, highlightthickness=0)
            scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
            scrollable_frame = ttk.Frame(canvas)
            
            # Configure scrolling
            def configure_scroll_region(event=None):
                canvas.configure(scrollregion=canvas.bbox("all"))
            
            def on_canvas_configure(event):
                # Update the inner frame width to match the canvas width
                canvas.itemconfig(canvas_frame, width=event.width)
            
            scrollable_frame.bind("<Configure>", configure_scroll_region)
            canvas.bind("<Configure>", on_canvas_configure)
            
            # Create the window in canvas
            canvas_frame = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            # Mouse wheel scrolling
            def on_mousewheel(event):
                canvas.yview_scroll(int(-1*(event.delta/120)), "units")
            
            def bind_mousewheel(event):
                canvas.bind_all("<MouseWheel>", on_mousewheel)
            
            def unbind_mousewheel(event):
                canvas.unbind_all("<MouseWheel>")
            
            # Bind mouse wheel events
            canvas.bind('<Enter>', bind_mousewheel)
            canvas.bind('<Leave>', unbind_mousewheel)
            
            # Add coefficient frames
            for i, coeff_name in enumerate(coeff_names):
                if coeff_name in self.coefficient_set.coefficients:
                    config = self.coefficient_set.coefficients[coeff_name]
                    frame = CoefficientInputFrame(scrollable_frame, coeff_name, config)
                    frame.pack(fill=tk.X, padx=10, pady=5)
                    self.coefficient_frames[coeff_name] = frame
            
            # Pack canvas and scrollbar
            scrollbar.pack(side="right", fill="y")
            canvas.pack(side="left", fill="both", expand=True)
            
            # Update scroll region after adding all frames
            scrollable_frame.update_idletasks()
            configure_scroll_region()
    
    def _update_button_states(self):
        """Update button states based on simulation readiness."""
        if self.is_simulation_ready:
            self.generate_button.config(state='normal', bg='#28a745', 
                                      text="🚀 Generate Samples")
            self.status_label.config(text="Ready to generate samples", foreground='blue')
        else:
            self.generate_button.config(state='disabled', bg='#6c757d',
                                      text="⏳ Processing...")
            self.status_label.config(text="Simulation in progress...", foreground='orange')
    
    def _show_results_indicator(self, csv_path: str, stats_path: str, sample_count: int):
        """Show the results indicator after successful simulation."""
        self.last_simulation_results = {
            'csv_path': csv_path,
            'stats_path': stats_path,
            'sample_count': sample_count
        }
        
        # Update status
        self.status_label.config(text=f"✅ Generated {sample_count:,} samples successfully!", 
                                foreground='green')
        
        # Show results frame
        self.results_frame.pack(side=tk.RIGHT, padx=(10, 0))
        
        # Flash the results indicator
        self._flash_results_indicator()
    
    def _flash_results_indicator(self):
        """Flash the results indicator to draw attention."""
        def flash(count=0):
            if count < 6:  # Flash 3 times (6 state changes)
                current_color = self.results_label.cget('foreground')
                new_color = 'green' if current_color == 'white' else 'white'
                self.results_label.config(foreground=new_color)
                self.root.after(300, lambda: flash(count + 1))
            else:
                self.results_label.config(foreground='green')
        
        flash()
    
    def _hide_results_indicator(self):
        """Hide the results indicator."""
        self.results_frame.pack_forget()
        self.last_simulation_results = None
    
    def _open_results_folder(self):
        """Open the results folder in file explorer."""
        if self.last_simulation_results:
            import subprocess
            import platform
            
            folder_path = os.path.dirname(self.last_simulation_results['csv_path'])
            
            try:
                if platform.system() == 'Windows':
                    subprocess.run(['explorer', folder_path])
                elif platform.system() == 'Darwin':  # macOS
                    subprocess.run(['open', folder_path])
                else:  # Linux
                    subprocess.run(['xdg-open', folder_path])
            except Exception as e:
                messagebox.showerror("Error", f"Could not open folder: {e}")
    
    def _browse_output_dir(self):
        """Browse for output directory."""
        directory = filedialog.askdirectory(initialdir=self.output_dir_var.get())
        if directory:
            self.output_dir_var.set(directory)
            self._hide_results_indicator()  # Hide results when changing output dir
    
    def _reset_defaults(self):
        """Reset all coefficients to default values."""
        if messagebox.askyesno("Reset", "Reset all coefficients to default values?"):
            self.coefficient_set = AerodynamicCoefficientSet()
            for name, frame in self.coefficient_frames.items():
                frame.config = self.coefficient_set.coefficients[name]
                frame._populate_values()
            
            # Hide results and update status
            self._hide_results_indicator()
            self.status_label.config(text="Reset to defaults - Ready to generate samples", 
                                   foreground='blue')
    
    def _validate_inputs(self):
        """Validate all user inputs."""
        try:
            # Validate coefficient configurations
            for name, frame in self.coefficient_frames.items():
                config = frame.get_config()
                self.coefficient_set.update_coefficient(name, config)
            
            # Validate simulation parameters
            if self.samples_var.get() <= 0:
                raise ValueError("Number of samples must be positive")
            
            if self.samples_var.get() > 1000000:
                if not messagebox.askyesno("Large Simulation", 
                    f"You requested {self.samples_var.get():,} samples. This may take a long time. Continue?"):
                    return
            
            messagebox.showinfo("Validation", "✅ All inputs are valid! Ready to generate samples.")
            self.status_label.config(text="✅ Validation passed - Ready to generate samples", 
                                   foreground='green')
            
        except ValueError as e:
            messagebox.showerror("Validation Error", str(e))
            self.status_label.config(text=f"❌ Validation failed: {str(e)}", foreground='red')
    
    def _run_simulation(self):
        """Run the Monte Carlo simulation."""
        try:
            # Validate inputs first
            for name, frame in self.coefficient_frames.items():
                config = frame.get_config()
                self.coefficient_set.update_coefficient(name, config)
            
            if self.samples_var.get() <= 0:
                raise ValueError("Number of samples must be positive")
            
            # Update button state to show simulation is running
            self.is_simulation_ready = False
            self._update_button_states()
            self._hide_results_indicator()
            
            # Get simulation parameters
            num_samples = self.samples_var.get()
            seed = int(self.seed_var.get()) if self.seed_var.get().strip() else None
            output_dir = self.output_dir_var.get()
            
            # Create simulator
            simulator = MonteCarloSimulator(self.coefficient_set, seed)
            
            # Create progress tracking
            progress = MonteCarloProgress(num_samples)
            progress_window = ProgressWindow(self.root, num_samples)
            progress.add_callback(progress_window.update_progress)
            
            # Run simulation in separate thread
            def run_simulation():
                try:
                    # Generate samples
                    samples_df = simulator.generate_samples(num_samples, progress)
                    
                    if progress_window.is_cancelled():
                        # Reset button state if cancelled
                        self.root.after(0, lambda: self._reset_simulation_state())
                        return
                    
                    # Export results
                    exporter = CSVExporter(output_dir)
                    csv_path = exporter.export_samples(samples_df)
                    
                    # Generate and export statistics
                    stats_df = simulator.generate_statistics(samples_df)
                    stats_path = exporter.export_statistics(stats_df)
                    
                    progress_window.close()
                    
                    # Update UI with success state
                    self.root.after(0, lambda: self._simulation_completed_successfully(
                        csv_path, stats_path, len(samples_df)
                    ))
                    
                except Exception as e:
                    progress_window.close()
                    self.root.after(0, lambda: self._simulation_failed(str(e)))
            
            # Start simulation thread
            thread = threading.Thread(target=run_simulation)
            thread.daemon = True
            thread.start()
            
        except ValueError as e:
            messagebox.showerror("Input Error", str(e))
            self._reset_simulation_state()
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred: {e}")
            self._reset_simulation_state()
    
    def _reset_simulation_state(self):
        """Reset simulation state after completion or cancellation."""
        self.is_simulation_ready = True
        self._update_button_states()
    
    def _simulation_completed_successfully(self, csv_path: str, stats_path: str, sample_count: int):
        """Handle successful simulation completion."""
        # Reset button state
        self._reset_simulation_state()
        
        # Show results indicator
        self._show_results_indicator(csv_path, stats_path, sample_count)
        
        # Show completion message
        messagebox.showinfo(
            "🎉 Simulation Complete!",
            f"Simulation completed successfully!\n\n"
            f"📊 Generated: {sample_count:,} samples\n"
            f"📁 Samples: {os.path.basename(csv_path)}\n"
            f"📈 Statistics: {os.path.basename(stats_path)}\n\n"
            f"📂 Output folder: {os.path.dirname(csv_path)}"
        )
    
    def _simulation_failed(self, error_message: str):
        """Handle simulation failure."""
        self._reset_simulation_state()
        self.status_label.config(text=f"❌ Simulation failed: {error_message}", foreground='red')
        messagebox.showerror("Simulation Error", f"Simulation failed:\n\n{error_message}")
    
    def _export_config(self):
        """Export current configuration to JSON file."""
        try:
            # Update coefficient set with current GUI values
            for name, frame in self.coefficient_frames.items():
                config = frame.get_config()
                self.coefficient_set.update_coefficient(name, config)
            
            # Save configuration
            filename = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )
            
            if filename:
                import json
                with open(filename, 'w') as f:
                    json.dump(self.coefficient_set.to_dict(), f, indent=2)
                
                messagebox.showinfo("Export", f"Configuration exported to {filename}")
        
        except Exception as e:
            messagebox.showerror("Export Error", str(e))
    
    def _import_config(self):
        """Import configuration from JSON file."""
        try:
            filename = filedialog.askopenfilename(
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )
            
            if filename:
                import json
                with open(filename, 'r') as f:
                    config_dict = json.load(f)
                
                # Update coefficient set
                for name, config_data in config_dict.items():
                    if name in self.coefficient_set.coefficients:
                        config = CoefficientConfig(
                            name=name,
                            default_value=config_data['default_value'],
                            variance=config_data['variance'],
                            min_value=config_data.get('min_value'),
                            max_value=config_data.get('max_value'),
                            distribution_type=DistributionType(config_data['distribution_type']),
                            description=config_data.get('description', '')
                        )
                        self.coefficient_set.update_coefficient(name, config)
                
                # Update GUI
                for name, frame in self.coefficient_frames.items():
                    frame.config = self.coefficient_set.coefficients[name]
                    frame._populate_values()
                
                # Hide results and update status
                self._hide_results_indicator()
                self.status_label.config(text="Configuration imported - Ready to generate samples", 
                                       foreground='blue')
                
                messagebox.showinfo("Import", f"Configuration imported from {filename}")
        
        except Exception as e:
            messagebox.showerror("Import Error", str(e))
    
    def _show_about(self):
        """Show about dialog."""
        messagebox.showinfo(
            "About",
            "Aerodynamic Coefficients Monte Carlo Simulation\n\n"
            "A comprehensive tool for generating Monte Carlo samples of\n"
            "aerodynamic coefficients for aircraft simulation and analysis.\n\n"
            "Features:\n"
            "• 64 aerodynamic coefficients (39 classical + 25 unified model)\n"
            "• Multiple probability distributions\n"
            "• Progress tracking\n"
            "• CSV export with statistics\n"
            "• Configuration save/load\n"
            "• C++ struct compatibility"
        )
    
    def run(self):
        """Start the GUI application."""
        self.root.mainloop()
