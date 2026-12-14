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
        # Dimensions
        leg_width = 0.416667
        top_width = 0.083333
        height = 0.475
        hole_diameter = 0.1375
    
        # Create and extrude outer rectangle
        outer = cq.Workplane("XY").rect(2*leg_width + top_width, leg_width).extrude(height)
    
        # Create and extrude inner rectangle
        inner = cq.Workplane("XY").rect(top_width, leg_width).extrude(height)
    
        # Subtract inner from outer to create U-shape
        table = outer.cut(inner)
    
        # Add hole in center of top surface
        table = (
            table.faces(">Z")
            .workplane()
            .hole(hole_diameter)
        )
    
        return table
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00996001/gpt_generated.stl')
