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
        square_size = 10       # side length of the base square
        base_extrude = 2       # small extrusion for the base along Y
        rect_width = square_size        # same length as square (X direction)
        rect_height = square_size / 2   # half the width of the square (Z direction)
        pillar_extrude = 50    # large extrusion for the pillar shaft along Y
    
        # Step 1: Create the base - square on XZ plane, extruded along Y
        base = (
            cq.Workplane("XZ")
            .rect(square_size, square_size)
            .extrude(base_extrude)
        )
    
        # Step 2: Create the pillar shaft - smaller rectangle on XZ plane, extruded along Y
        # The smaller rectangle has the same length (X) but half the width (Z)
        # It should be centered at the same location as the square
        pillar = (
            cq.Workplane("XZ")
            .rect(rect_width, rect_height)
            .extrude(pillar_extrude)
        )
    
        # Combine base and pillar
        result = base.union(pillar)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00522404/gpt_generated.stl')
