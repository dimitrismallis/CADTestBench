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
        # Dimensions
        main_length = 0.982759
        main_width = 0.124138
        cutout_length = 0.444828
        cutout_width = main_width  # same width as main rectangle
        extrude_height = 0.827586
    
        # The profile: main rectangle minus two corner cutouts
        # Working with bottom-left at origin for clarity
        # Main rect: x=[0, main_length], y=[0, main_width]
        # Left cutout: x=[0, cutout_length], y=[0, cutout_width]
        # Right cutout: x=[main_length-cutout_length, main_length], y=[0, cutout_width]
    
        # Since cutout_width == main_width, the cutouts go full height
        # Remaining: central strip x=[cutout_length, main_length-cutout_length]
    
        center_start = cutout_length
        center_end = main_length - cutout_length
        center_length = center_end - center_start  # 0.982759 - 2*0.444828 = 0.093103
    
        # Build the profile as a closed wire using points
        # The shape is just the central strip
        # Points (counter-clockwise from bottom-left of central strip):
        pts = [
            (center_start, 0),
            (center_end, 0),
            (center_end, main_width),
            (center_start, main_width),
        ]
    
        # Create the profile using Sketch approach
        # Actually, let's use the fluent API with a polygon
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(extrude_height)
        )
    
        # Translation: center with respect to width (Y direction) and adjust height
        # Center in Y: shift by -main_width/2
        # Center in X: shift by -main_length/2 (to center the overall shape)
        # Height adjustment: 0.077586 in Z
    
        # The object currently has its base at Z=0
        # Center in X relative to main rectangle center: 
        #   The central strip center is at x = (center_start + center_end)/2 = main_length/2
        #   So centering in X means shifting by -main_length/2
        # Center in Y: shift by -main_width/2
        # Height: shift by 0.077586
    
        tx = -main_length / 2
        ty = -main_width / 2
        tz = 0.077586
    
        result = result.translate((tx, ty, tz))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00984234/gpt_generated.stl')
