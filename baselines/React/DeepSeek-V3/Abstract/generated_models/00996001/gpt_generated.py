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
        # Define dimensions
        leg_width = 20  # Width of the vertical legs
        top_width = 10  # Width of the horizontal top
        height = 50     # Height of the table
        length = 100    # Total length of the table
        hole_diameter = 8  # Diameter of center hole
        fillet_radius = 3  # Radius for edge fillets
    
        # Create U-shaped sketch
        table = (
            cq.Workplane("XY")
            # Start at bottom left corner
            .moveTo(-length/2, 0)
            # Left vertical leg (twice as wide as top)
            .hLine(leg_width)
            .vLine(height)
            # Horizontal top
            .hLine(length - leg_width*2)
            # Right vertical leg
            .vLine(-height)
            .hLine(leg_width)
            .close()  # Complete the U-shape
            # Extrude to create 3D table
            .extrude(top_width)
            # Add fillets where legs meet top
            .edges("|Z").fillet(fillet_radius)
            # Add through hole in center of top surface
            .faces(">Z")
            .workplane()
            .circle(hole_diameter/2)
            .cutThruAll()
        )
    
        return table
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00996001/gpt_generated.stl')
