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
        # First rectangle (box)
        length1 = 0.75
        width1 = 0.75
        height1 = 0.00195
    
        # Second rectangle (box)
        length2 = 0.281257
        width2 = 0.0625
        height2 = height1 / 2  # remaining half height
    
        # Create the first box centered at origin
        # It spans: x: [-0.375, 0.375], y: [-0.375, 0.375], z: [-0.000975, 0.000975]
        first_box = cq.Workplane("XY").box(length1, width1, height1)
    
        # The second box connects to the right edge of the first box
        # Right edge of first box is at x = 0.375
        # It starts halfway up the height of the first box: z_start = 0 (midpoint of first box)
        # The second box is centered in y (width2/2 from center)
        # Position: x center = 0.375 + length2/2, y center = 0, z center = 0 + height2/2
    
        x_center2 = length1 / 2 + length2 / 2
        y_center2 = 0.0
        z_center2 = 0.0 + height2 / 2  # starts at z=0 (halfway up first box), goes up
    
        second_box = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(x_center2, y_center2, z_center2))
            .box(length2, width2, height2)
        )
    
        # Combine both boxes
        result = first_box.union(second_box)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00000960/gpt_generated.stl')
