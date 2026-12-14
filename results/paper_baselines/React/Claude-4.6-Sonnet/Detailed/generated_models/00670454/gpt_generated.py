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
        length = 1.125      # X direction
        width = 1.5         # Y direction
        height = 0.039474   # Z direction (thickness)
    
        hole_diameter = 0.059211
        hole_radius = hole_diameter / 2
    
        # Inset from edges
        inset_length = 0.108553   # inset from left/right edges (X direction)
        inset_width = 0.098684    # inset from top/bottom edges (Y direction)
    
        # Create the base rectangular plate
        result = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # Hole positions:
        # Left side: x = -length/2 + inset_length
        # Top hole: y = width/2 - inset_width
        # Bottom hole: y = -width/2 + inset_width
        hole_x = -length / 2 + inset_length
        hole_y_top = width / 2 - inset_width
        hole_y_bottom = -width / 2 + inset_width
    
        # Add holes through the plate
        result = (
            result
            .faces(">Z")
            .workplane()
            .pushPoints([(hole_x, hole_y_top), (hole_x, hole_y_bottom)])
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00670454/gpt_generated.stl')
