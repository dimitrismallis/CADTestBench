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
        # Main whistle body - short, wide cylinder
        cylinder_diameter = 30
        cylinder_height = 15
        whistle = cq.Workplane("XY").cylinder(cylinder_height, cylinder_diameter/2)
    
        # Create the rectangular block (mouthpiece) that extends from the cylinder
        block_width = 5
        block_height = 3
        block_length = 40
    
        # Get the cylindrical face we want to attach to
        cyl_face = whistle.faces(">Y and %CYLINDER").val()
    
        # Create workplane at face center, rotated to face outward
        center = cyl_face.Center()
        result = (
            cq.Workplane("XY", origin=center)
            .transformed(rotate=(90, 0, 0))  # Rotate to face outward
            .rect(block_width, block_height)
            .extrude(block_length)
        )
    
        # Combine with original cylinder
        return whistle.union(result)
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00689273/gpt_generated.stl')
