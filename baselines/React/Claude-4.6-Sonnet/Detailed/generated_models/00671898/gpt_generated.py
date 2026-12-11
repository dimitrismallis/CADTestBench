import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        base_length = 0.676776  # total X length
        peak1_h = 0.102138      # height of first (left) peak
        trough1_h = 0.059507    # height of trough between peak1 and peak2
        peak2_h = 0.135891      # height of center peak (equilateral triangle)
        trough2_h = 0.05773     # height of trough between peak2 and peak3
        peak3_h = 0.089704      # height of third (right) peak
        base_width = 0.20312    # base width (not used for extrusion directly)
        extrude_depth = 0.75    # extrusion depth
        x_translate = -0.349931 # X translation
    
        # X positions - divide base into 6 equal segments
        # Points: left_base, peak1, trough1, peak2(center), trough2, peak3, right_base
        seg = base_length / 6.0
    
        x0 = 0.0                    # left base
        x1 = seg * 1               # peak 1
        x2 = seg * 2               # trough 1
        x3 = seg * 3               # peak 2 (center)
        x4 = seg * 4               # trough 2
        x5 = seg * 5               # peak 3
        x6 = base_length            # right base
    
        # Define the 2D profile points (mountain silhouette)
        # Going around the profile: base left -> peak1 -> trough1 -> peak2 -> trough2 -> peak3 -> base right -> back to start
        profile_points = [
            (x0, 0.0),          # left base corner
            (x1, peak1_h),      # peak 1
            (x2, trough1_h),    # trough 1
            (x3, peak2_h),      # peak 2 (center, equilateral)
            (x4, trough2_h),    # trough 2
            (x5, peak3_h),      # peak 3
            (x6, 0.0),          # right base corner
        ]
    
        # Create the 2D profile as a closed polygon
        # Use the Workplane wire approach
        result = (
            cq.Workplane("XY")
            .polyline(profile_points)
            .close()
            .extrude(extrude_depth)
            .translate((x_translate, 0, 0))
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00671898/gpt_generated.stl')
