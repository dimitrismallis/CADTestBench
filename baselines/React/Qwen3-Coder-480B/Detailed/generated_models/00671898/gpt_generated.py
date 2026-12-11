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
        # Given parameters
        base_length = 0.676776
        base_width = 0.20312
        extrude_height = 0.75
        x_translation = -0.349931
    
        # Heights at key points
        peak1_height = 0.102138
        trough1_2_height = 0.059507
        peak2_height = 0.135891  # Center triangle peak
        trough2_3_height = 0.05773
        peak3_height = 0.089704
    
        # Define points for the mountain profile
        points = [
            (0.0, 0.0),
            (base_length * 0.166, peak1_height),     # Peak 1
            (base_length * 0.333, trough1_2_height), # Trough 1-2
            (base_length * 0.5, peak2_height),       # Peak 2 (center)
            (base_length * 0.666, trough2_3_height), # Trough 2-3
            (base_length * 0.833, peak3_height),     # Peak 3
            (base_length, 0.0)
        ]
    
        # Create the 2D profile and close it properly
        profile = cq.Workplane("XY").polyline(points).close()
    
        # Extrude to create 3D object
        result = profile.extrude(base_width)
    
        # Translate along x-axis
        result = result.translate((x_translation, 0, 0))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00671898/gpt_generated.stl')
