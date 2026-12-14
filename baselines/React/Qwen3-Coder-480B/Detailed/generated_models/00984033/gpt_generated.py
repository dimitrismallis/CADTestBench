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
        length = 1.5
        width = 0.017559
        height = 0.546823
    
        hole_diameter = 0.301003
    
        first_hole_x_offset = 0.446488
        first_hole_y_offset = 0.050167
    
        spacing = hole_diameter + 0.050167
    
        # Create the rectangular plate, centered at origin
        plate = cq.Workplane("XY").box(length, width, height)
    
        # Calculate hole positions in global coordinates
        # Box spans from -length/2 to +length/2 in X, -width/2 to +width/2 in Y
        # Original spec has (0,0) at bottom-left corner
        # So we need to map: 
        #   X_original=0 -> X_global=-length/2
        #   Y_original=0 -> Y_global=-width/2
    
        hole_positions = []
        for i in range(3):
            x_original = first_hole_x_offset + i * spacing
            y_original = first_hole_y_offset  # from top edge
    
            # Convert to global coordinates
            x_global = x_original - length/2
            y_global = width/2 - y_original  # Flip because we measure from top
    
            hole_positions.append((x_global, y_global))
    
        # Select top face and create workplane, then place holes
        result = (plate
                  .faces(">Z")  # Select top face
                  .workplane()  # Create workplane on top face
                  .pushPoints(hole_positions)  # Push all hole positions
                  .hole(hole_diameter))  # Create holes at all positions
    
        # Rotate 180 degrees around Z-axis
        result = result.rotate((0, 0, 0), (0, 0, 1), 180)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00984033/gpt_generated.stl')
