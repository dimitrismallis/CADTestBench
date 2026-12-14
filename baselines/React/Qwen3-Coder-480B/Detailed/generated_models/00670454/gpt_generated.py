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
        length = 1.125          # X dimension
        width = 1.5             # Y dimension
        height = 0.039474       # Z dimension
        hole_diameter = 0.059211
        inset_x = 0.108553      # Inset in length direction (X)
        inset_y = 0.098684      # Inset in width direction (Y)
    
        # Create the base rectangle and extrude
        result = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # Select the top face and create a workplane
        result = result.faces(">Z").workplane()
    
        # On this face:
        # X ranges from -0.5625 to +0.5625 (length = 1.125)
        # Y ranges from -0.75 to +0.75 (width = 1.5)
    
        # Holes are on the left side (minimum X) and at top and bottom (max/min Y)
        # Inset from left edge (X): inset_x = 0.108553
        # Inset from top/bottom edges (Y): inset_y = 0.098684
    
        x_hole = -length/2 + inset_x  # Position from left edge
        y_top = width/2 - inset_y     # Position from top edge
        y_bottom = -width/2 + inset_y # Position from bottom edge
    
        # Create holes at the calculated positions
        result = result.pushPoints([(x_hole, y_top), (x_hole, y_bottom)]).hole(hole_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00670454/gpt_generated.stl')
