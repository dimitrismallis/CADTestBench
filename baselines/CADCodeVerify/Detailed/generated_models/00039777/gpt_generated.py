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
        height = 0.103604
        length = 0.725228
    
        # Calculate the y-offset for the "split" top edges
        y_offset = length / 4 + 0.0155
    
        # Vertices as specified in the prompt
        pts = [
            (0, 0),
            (length, 0),
            (0.932436, y_offset),
            (1.05676, length / 2),
            (0.932436, length - y_offset),
            (length, length),
            (0, length),
        ]
    
        # Create the 2D profile
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(height)
        )
    
        # Center the object in XY for better orientation (optional)
        # Compute bounding box center
        min_x = min(p[0] for p in pts)
        max_x = max(p[0] for p in pts)
        min_y = min(p[1] for p in pts)
        max_y = max(p[1] for p in pts)
        center_x = (min_x + max_x) / 2
        center_y = (min_y + max_y) / 2
    
        # Translate so that the center is at (0,0)
        result = result.translate((-center_x, -center_y, 0))
    
        # Optionally, rotate so that the "base" is along X axis (already is)
        # If further rotation is needed, adjust here
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00039777/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00039777/gpt_generated.step')
