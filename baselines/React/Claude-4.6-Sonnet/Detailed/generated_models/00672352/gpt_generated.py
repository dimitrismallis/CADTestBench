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
        length = 0.75
        width = 0.375
        height = 0.015611
    
        hole_diameter = 0.09375
        hole_radius = hole_diameter / 2  # 0.046875
        padding = 0.015625
    
        # The box is centered at origin by default
        # Right edge at x = length/2 = 0.375
        # Top edge at y = width/2 = 0.1875
    
        # Hole center position (from center of box)
        hole_x = (length / 2) - padding - hole_radius  # 0.375 - 0.015625 - 0.046875 = 0.3125
        hole_y = (width / 2) - padding - hole_radius   # 0.1875 - 0.015625 - 0.046875 = 0.125
    
        result = (
            cq.Workplane("XY")
            .box(length, width, height)
            .faces(">Z")
            .workplane()
            .center(hole_x, hole_y)
            .circle(hole_radius)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00672352/gpt_generated.stl')
