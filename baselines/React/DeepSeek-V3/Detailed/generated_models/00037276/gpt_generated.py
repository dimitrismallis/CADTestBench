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
        # Define parameters
        large_dia = 0.485133
        small_dia = 0.157385
        total_length = 0.993343
        width = 0.243343
    
        # Calculate radii and center distance
        large_r = large_dia / 2
        small_r = small_dia / 2
        center_dist = total_length - (large_r + small_r)
    
        # Create the chain link profile
        link = (
            cq.Workplane("XY")
            # Start at top of large circle
            .moveTo(large_r, 0)
            # Draw top tangent line and arc
            .lineTo(center_dist - small_r, 0)
            .threePointArc((center_dist, small_r), (center_dist - small_r, small_r))
            # Draw bottom tangent line and arc
            .lineTo(large_r, small_r)
            .threePointArc((0, 0), (large_r, 0))
            .close()
            # Extrude symmetrically
            .extrude(width/2, both=True)
            # Add fillets to inner edges
            .edges("|Z").fillet(0.02)
            # Add chamfer to outer edges
            .edges(">X or <X").chamfer(0.01)
            # Add holes for rollers
            .faces(">Z").workplane()
            .moveTo(0, 0)
            .circle(large_r).cutThruAll()
            .moveTo(center_dist, 0)
            .circle(small_r).cutThruAll()
        )
    
        return link
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00037276/gpt_generated.stl')
