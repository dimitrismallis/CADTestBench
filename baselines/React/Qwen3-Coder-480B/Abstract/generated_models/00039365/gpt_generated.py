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
        # Start with a workplane
        wp = cq.Workplane("XY")
    
        # Create a parallelogram by defining its vertices
        # Parallelogram with base 10, height 5, and slant 3
        parallelogram = (
            wp
            .moveTo(0, 0)
            .lineTo(10, 0)
            .lineTo(13, 5)
            .lineTo(3, 5)
            .close()
        )
    
        # Extrude the parallelogram to create a 3D solid
        extruded_parallelogram = parallelogram.extrude(8)
    
        # Select the top face and create a workplane on it
        top_face_wp = extruded_parallelogram.faces(">Z").workplane()
    
        # Draw a square on the top face (centered at the parallelogram's center)
        # The center of the parallelogram is at ((0+10+13+3)/4, (0+0+5+5)/4) = (6.5, 2.5)
        square_hole = top_face_wp.center(6.5, 2.5).rect(4, 4)
    
        # Cut through all to create the hole
        result = square_hole.cutThruAll()
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00039365/gpt_generated.stl')
