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
        rect_length = 0.525
        rect_width = 0.75
        rect_height = 0.1125
        trap_top = 0.525  # same as rectangle length
        trap_bottom = 0.3
        trap_height = 0.1125
    
        # Create rectangular base
        base = cq.Workplane("XY").box(rect_length, rect_width, rect_height, centered=True)
    
        # Create inverted trapezoidal prism on top
        trapezoid = (
            cq.Workplane("XZ")  # Work in XZ plane for trapezoid profile
            .moveTo(-trap_bottom/2, 0)  # Start at bottom (narrower side)
            .lineTo(trap_bottom/2, 0)
            .lineTo(trap_top/2, trap_height)  # Wider side at top
            .lineTo(-trap_top/2, trap_height)
            .close()
            .extrude(rect_width)  # Extrude along Y axis
            .translate((0, 0, rect_height))  # Move up to sit on top of base
        )
    
        # Combine both parts
        result = base.union(trapezoid)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00681760/gpt_generated.stl')
