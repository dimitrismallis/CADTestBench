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
        large_d = 10.0  # Larger circle diameter
        small_d = 6.0   # Smaller circle diameter
        thickness = 3.0 # Extrusion thickness
    
        # Calculate center distance (approx. large diameter)
        center_dist = large_d * 0.9  # Slightly less than diameter for proper tangency
    
        # Create the chain link profile
        link = (
            cq.Workplane("XY")
            # Draw the larger circle (right side)
            .moveTo(center_dist/2, 0)
            .circle(large_d/2)
            # Draw the smaller circle (left side)
            .moveTo(-center_dist/2, 0)
            .circle(small_d/2)
            # Create tangent lines between circles
            .moveTo(-center_dist/2, small_d/2)
            .lineTo(center_dist/2, large_d/2)
            .moveTo(-center_dist/2, -small_d/2)
            .lineTo(center_dist/2, -large_d/2)
            # Convert to wire and extrude
            .toPending()
            .extrude(thickness)
        )
    
        return link
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00037276/gpt_generated.stl')
