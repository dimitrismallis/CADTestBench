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
        # Main dimensions
        main_diameter = 1.5
        main_height = 0.1
        hole_diameter = 0.1124
    
        # Calculate hole positions
        main_radius = main_diameter / 2
        hole_radius = hole_diameter / 2
        padding = 0.041187
        offset = main_radius - hole_radius - padding
    
        # Create main cylinder
        part = cq.Workplane("XY").cylinder(main_height, main_radius)
    
        # Add holes in square pattern
        part = (
            part.faces(">Z").workplane()
            .rect(offset * 2, offset * 2, forConstruction=True)
            .vertices()
            .hole(hole_diameter)
        )
    
        # Rotate 45 degrees to make holes diagonal
        part = part.rotate((0,0,0), (0,0,1), 45)
    
        # Rotate 90 degrees around Y-axis
        part = part.rotate((0,0,0), (0,1,0), 90)
    
        # Center the part
        part = part.translate((0, -main_height/2, 0))
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00034243/gpt_generated.stl')
