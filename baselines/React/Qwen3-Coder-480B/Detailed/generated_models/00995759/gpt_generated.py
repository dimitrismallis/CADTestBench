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
        length = 0.75
        width = 0.5
        height = 0.375
        semi_circle_diameter = 0.5357
        semi_circle_radius = semi_circle_diameter / 2
    
        # Create the base rectangular solid
        base = cq.Workplane("XY").box(length, width, height)
    
        # Select one of the longer faces (length x height) for the semi-circular cutout
        # Let's choose the face at +Y/2 (positive Y direction)
        cutout_face = base.faces(">Y")
    
        # Create a workplane on this face
        wp_on_face = cutout_face.workplane()
    
        # Create a semi-circle using arc construction
        # We want a semi-circle with flat side down, centered on the face
        semi_circle_sketch = (
            wp_on_face
            .moveTo(-semi_circle_radius, 0)
            .lineTo(semi_circle_radius, 0)
            .threePointArc((0, semi_circle_radius), (-semi_circle_radius, 0))
            .close()
        )
    
        # Cut the semi-circle through the solid
        result = base.cutThruAll(semi_circle_sketch)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00995759/gpt_generated.stl')
