#ifndef AERODYNAMIC_COEFFICIENTS_H
#define AERODYNAMIC_COEFFICIENTS_H

struct AerodynamicCoefficients {
    // Basic aircraft parameters
    float s = 0.9f;                    // Wing area
    float b = 3.0f;                    // Wing span
    float c = 0.3f;                    // Mean aerodynamic chord
    float mcoeff = 50.0f;              // Mass coefficient
    float oswald = 0.9f;               // Oswald efficiency factor
    float alpha_stall = 0.4712f;       // Stall angle of attack

    // Control limits
    float deltaa_max = 0.3491f;        // Maximum aileron deflection
    float deltae_max = 0.3491f;        // Maximum elevator deflection
    float deltar_max = 0.3491f;        // Maximum rudder deflection

    // ====================================================================
    // UNIFIED AERODYNAMIC MODEL COEFFICIENTS
    // ====================================================================
    
    // CL coefficients for unified model
    float cl_base_0 = 0.195343f;       // Unified model: Base lift coefficient
    float cl_base_alpha = 0.111981f;   // Unified model: Lift coefficient due to alpha
    float cl_deltae = 0.015900f;       // Unified model: Lift coefficient due to elevator
    float cl_deltaf = 0.009675f;       // Unified model: Lift coefficient due to flaps
    float cl_deltaa_L = 0.006162f;     // Unified model: Lift coefficient due to left aileron
    float cl_deltaa_R = 0.006168f;     // Unified model: Lift coefficient due to right aileron
    float cl_cmu = 2.252691f;          // Unified model: Lift coefficient due to propulsion
    float cl_alpha_cmu = 0.031598f;    // Unified model: Lift coefficient alpha-propulsion interaction
    
    // CD coefficients for unified model
    float cd_base_0 = 0.071087f;       // Unified model: Base drag coefficient
    float cd_deltae = 0.000139f;       // Unified model: Drag coefficient due to elevator
    float cd_deltaf = 0.005921f;       // Unified model: Drag coefficient due to flaps
    float cd_deltaa_L = 0.001166f;     // Unified model: Drag coefficient due to left aileron
    float cd_deltaa_R = 0.003391f;     // Unified model: Drag coefficient due to right aileron
    float cd_cmu = 1.273205f;          // Unified model: Drag coefficient due to propulsion
    float cd_alpha_cmu = 0.064856f;    // Unified model: Drag coefficient alpha-propulsion interaction
    float cd_k_base = 0.046f;          // Unified model: Base induced drag factor
    float cd_k_controls = 0.01f/120.0f; // Unified model: Controls induced drag factor
    
    // CM coefficients for unified model
    float cm_base_0 = 0.340124f;       // Unified model: Base pitching moment coefficient
    float cm_base_alpha = -0.035189f;  // Unified model: Pitching moment coefficient due to alpha
    float cm_deltae = -0.077253f;      // Unified model: Pitching moment coefficient due to elevator
    float cm_deltaf = 0.008949f;       // Unified model: Pitching moment coefficient due to flaps
    float cm_deltaa_L = 0.001488f;     // Unified model: Pitching moment coefficient due to left aileron
    float cm_deltaa_R = 0.000651f;     // Unified model: Pitching moment coefficient due to right aileron
    float cm_cmu = 0.603072f;          // Unified model: Pitching moment coefficient due to propulsion
    float cm_alpha_cmu = 0.079124f;    // Unified model: Pitching moment alpha-propulsion interaction
    float cm_alpha_deltae = -0.000863f; // Unified model: Pitching moment alpha-elevator interaction
    float cm_post_stall_0 = -0.343986f; // Unified model: Post-stall pitching moment base
    float cm_post_stall_cl = -1.359063f; // Unified model: Post-stall pitching moment due to CL
};

#endif // AERODYNAMIC_COEFFICIENTS_H