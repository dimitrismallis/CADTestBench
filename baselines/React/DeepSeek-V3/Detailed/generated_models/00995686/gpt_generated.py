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
        outer_diameter = 0.702675
        wall_thickness = 0.049281
        width = 0.75
        inner_diameter = outer_diameter - 2 * wall_thickness
    
        # Create hollow cylinder
        pipe = (
            cq.Workplane("XY")
            .cylinder(width, outer_diameter/2)
            .cut(cq.Workplane("XY")
                 .cylinder(width, inner_diameter/2)
                )
        )
    
        # Create smaller cutting box (about 60 degrees of arc)
        cut_width = outer_diameter * 0.5  # Reduced from previous version
        cutter = (
            cq.Workplane("XY")
            .box(cut_width, outer_diameter, width)
            .translate((outer_diameter/2, 0, 0))
            .rotate((0,0,0), (0,0,1), 15)  # Rotate 15 degrees for better opening shape
        )
    
        # Cut the box from the pipe and add fillets
        result = (
            pipe.cut(cutter)
            .edges("|Z and >X").fillet(0.02)  # Fillet inner edges
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00995686/gpt_generated.stl')
