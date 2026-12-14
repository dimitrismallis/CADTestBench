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
        base_width = 30
        base_height = 20
        base_extrusion = 15
        extension_width = 40
        extension_height = 25
        extension_extrusion = 5
        fillet_radius = 2
    
        # First trapezoid (right trapezoid with right angle at bottom left)
        trapezoid1 = (
            cq.Sketch()
            .trapezoid(base_width, base_height, 45)  # 45° creates right trapezoid
            .reset()
        )
    
        # Extrude first trapezoid and add fillets to vertical edges
        base = (
            cq.Workplane("XY")
            .placeSketch(trapezoid1)
            .extrude(base_extrusion)
            .edges("|Z")
            .fillet(fillet_radius)
        )
    
        # Second trapezoid (right trapezoid with right angle at bottom right)
        trapezoid2 = (
            cq.Sketch()
            .trapezoid(extension_width, extension_height, 135)  # 135° creates mirrored right trapezoid
            .reset()
        )
    
        # Calculate offset to align the vertical sides
        offset_x = base_width - (extension_height * math.tan(math.radians(45)))
    
        # Place and extrude second trapezoid, aligned with first one
        extension = (
            cq.Workplane("XY")
            .workplane(offset=0, origin=(offset_x, 0, 0))
            .placeSketch(trapezoid2)
            .extrude(extension_extrusion)
            .edges("|Z")
            .fillet(fillet_radius)
        )
    
        # Combine both shapes
        final_result = base.union(extension)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00523882/gpt_generated.stl')
