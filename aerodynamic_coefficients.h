#ifndef AERODYNAMIC_COEFFICIENTS_H
#define AERODYNAMIC_COEFFICIENTS_H

// ArduPilot SITL compatible aerodynamic coefficients structure
// Based on ArduPilot/libraries/SITL/SIM_Plane.h coefficient_update_data struct
struct AerodynamicCoefficients {
    // ====================================================================
    // GEOMETRY PARAMETERS
    // ====================================================================
    float s = 0.45f;                   // Wing area (m²)
    float b = 1.88f;                   // Wing span (m)
    float c = 0.24f;                   // Mean aerodynamic chord (m)
    
    // ====================================================================
    // LIFT COEFFICIENTS
    // ====================================================================
    float c_lift_0 = 0.56f;            // Base lift coefficient
    float c_lift_deltae = 0.0f;        // Lift coefficient due to elevator deflection
    float c_lift_a = 6.9f;             // Lift coefficient due to angle of attack
    float c_lift_q = 0.0f;             // Lift coefficient due to pitch rate
    
    // ====================================================================
    // ADDITIONAL PARAMETERS
    // ====================================================================
    float mcoeff = 50.0f;              // Mass coefficient
    float oswald = 0.9f;               // Oswald efficiency factor
    float alpha_stall = 0.4712f;       // Stall angle of attack (rad)
    
    // ====================================================================
    // DRAG COEFFICIENTS
    // ====================================================================
    float c_drag_0 = 0.03f;            // Base drag coefficient
    float c_drag_q = 0.0f;             // Drag coefficient due to pitch rate
    float c_drag_deltae = 0.0f;        // Drag coefficient due to elevator deflection
    float c_drag_p = 0.1f;             // Drag coefficient due to roll rate
    float c_drag_a = 0.30f;            // Drag coefficient due to angle of attack
    
    // ====================================================================
    // SIDE FORCE COEFFICIENTS
    // ====================================================================
    float c_y_0 = 0.0f;                // Base side force coefficient
    float c_y_b = -0.98f;              // Side force coefficient due to sideslip angle
    float c_y_p = 0.0f;                // Side force coefficient due to roll rate
    float c_y_r = 0.0f;                // Side force coefficient due to yaw rate
    float c_y_deltaa = 0.0f;           // Side force coefficient due to aileron deflection
    float c_y_deltar = -0.2f;          // Side force coefficient due to rudder deflection
    
    // ====================================================================
    // ROLL MOMENT COEFFICIENTS
    // ====================================================================
    float c_l_0 = 0.0f;                // Base roll moment coefficient
    float c_l_p = -1.0f;               // Roll moment coefficient due to roll rate
    float c_l_b = -0.12f;              // Roll moment coefficient due to sideslip angle
    float c_l_r = 0.14f;               // Roll moment coefficient due to yaw rate
    float c_l_deltaa = 0.25f;          // Roll moment coefficient due to aileron deflection
    float c_l_deltar = -0.037f;        // Roll moment coefficient due to rudder deflection
    
    // ====================================================================
    // PITCH MOMENT COEFFICIENTS
    // ====================================================================
    float c_m_0 = 0.045f;              // Base pitch moment coefficient
    float c_m_a = -0.7f;               // Pitch moment coefficient due to angle of attack
    float c_m_q = -20.0f;              // Pitch moment coefficient due to pitch rate
    float c_m_deltae = 1.0f;           // Pitch moment coefficient due to elevator deflection
    
    // ====================================================================
    // YAW MOMENT COEFFICIENTS
    // ====================================================================
    float c_n_0 = 0.0f;                // Base yaw moment coefficient
    float c_n_b = 0.25f;               // Yaw moment coefficient due to sideslip angle
    float c_n_p = 0.022f;              // Yaw moment coefficient due to roll rate
    float c_n_r = -1.0f;               // Yaw moment coefficient due to yaw rate
    float c_n_deltaa = 0.0f;           // Yaw moment coefficient due to aileron deflection
    float c_n_deltar = 0.1f;           // Yaw moment coefficient due to rudder deflection
    
    // ====================================================================
    // CONTROL SURFACE LIMITS
    // ====================================================================
    float deltaa_max = 0.3491f;        // Maximum aileron deflection (rad)
    float deltae_max = 0.3491f;        // Maximum elevator deflection (rad)
    float deltar_max = 0.3491f;        // Maximum rudder deflection (rad)
};

#endif // AERODYNAMIC_COEFFICIENTS_H