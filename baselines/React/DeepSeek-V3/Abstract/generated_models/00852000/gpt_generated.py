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
        # Main square parameters
        square_size = 40  # Increased size for better visibility
        square_height = 12
    
        # Create the base square and hollow it out
        result = (
            cq.Workplane("XY")
            .rect(square_size, square_size)
            .extrude(square_height)
            .faces(">Z")
            .shell(3)  # Increased wall thickness to 3mm
        )
    
        # Add central cylinder (taller than before)
        center_cyl_height = square_height - 2
        result = (
            result
            .faces(">Z")
            .workplane()
            .circle(6)  # Slightly larger center cylinder
            .extrude(center_cyl_height)
        )
    
        # Add four corner cylinders (more distinct height difference)
        corner_offset = square_size/2 - 6  # Adjusted position
        corner_cyl_height = square_height - 6  # More height difference
        result = (
            result
            .faces(">Z")
            .workplane()
            .rect(square_size - 8, square_size - 8, forConstruction=True)  # Closer to corners
            .vertices()
            .circle(4)  # Slightly larger corner cylinders
            .extrude(corner_cyl_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00852000/gpt_generated.stl')
