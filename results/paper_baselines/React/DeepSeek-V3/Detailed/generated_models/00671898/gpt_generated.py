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
        # Define all given parameters
        total_length = 0.676776
        width = 0.20312
        peak1 = 0.102138
        trough1 = 0.059507
        peak2 = 0.135891
        trough2 = 0.05773
        peak3 = 0.089704
        extrude_length = 0.75
        x_translation = -0.349931
    
        # Calculate exact positions
        x_start = 0
        x_end = total_length
        x_center = x_end / 2
    
        # Center (equilateral) triangle calculations
        equilateral_side = peak2 * 2 / math.sqrt(3)  # height to side length conversion
        x_trough1 = x_center - equilateral_side/2
        x_trough2 = x_center + equilateral_side/2
    
        # Left (scalene) triangle points
        left_peak_x = x_trough1 * 0.6  # Position peak at 60% of left segment
        # Right (scalene) triangle points
        right_peak_x = x_trough2 + (x_end - x_trough2) * 0.4  # Position peak at 40% of right segment
    
        # Create points for the mountain profile
        points = [
            (x_start, 0),            # Start of base
            (x_trough1, trough1),    # First trough
            (left_peak_x, peak1),    # Left peak
            (x_center, peak2),       # Center peak
            (x_trough2, trough2),    # Second trough
            (right_peak_x, peak3),   # Right peak
            (x_end, 0)               # End of base
        ]
    
        # Create the 2D profile
        profile = (
            cq.Workplane("XY")
            .moveTo(points[0][0], points[0][1])
            .polyline(points[1:])    # Connect all points
            .close()                 # Close the wire back to start
        )
    
        # Extrude to create 3D object using specified length
        mountain = profile.extrude(extrude_length)
    
        # Center the object and apply specified translation
        mountain = mountain.translate((x_translation - x_center, 0, 0))
    
        return mountain
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00671898/gpt_generated.stl')
