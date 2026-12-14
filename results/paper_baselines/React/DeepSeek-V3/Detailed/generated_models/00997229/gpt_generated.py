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
        rect_length = 0.848067
        rect_width = 0.197368
        small_circle_dia = 0.157782
        large_circle_dia = 0.196626
        hole_dia = 0.094737
        thickness = 0.2
        fillet_radius = 0.02
    
        # Create the rectangular handle
        handle = (
            cq.Workplane("XY")
            .rect(rect_length - (small_circle_dia + large_circle_dia)/2, rect_width)
            .extrude(thickness)
        )
    
        # Create the small circle end
        small_end = (
            cq.Workplane("XY")
            .center(-rect_length/2, 0)
            .circle(small_circle_dia/2)
            .extrude(thickness)
        )
    
        # Create the large circle end
        large_end = (
            cq.Workplane("XY")
            .center(rect_length/2, 0)
            .circle(large_circle_dia/2)
            .extrude(thickness)
        )
    
        # Combine all parts
        wrench = (
            handle
            .union(small_end)
            .union(large_end)
        )
    
        # Add fillets to vertical edges of the handle
        wrench = (
            wrench
            .edges("|Z")
            .fillet(fillet_radius)
        )
    
        # Add holes to both ends
        wrench = (
            wrench
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(-rect_length/2, 0)
            .hole(hole_dia)
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(rect_length/2, 0)
            .hole(hole_dia)
        )
    
        return wrench
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00997229/gpt_generated.stl')
