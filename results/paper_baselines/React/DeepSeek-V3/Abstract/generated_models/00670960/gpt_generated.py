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
        rect_length = 30  # longer dimension
        rect_width = 25   # shorter dimension
        extrude_height = 3
    
        # Trapezium dimensions (isosceles)
        trapezium_base = rect_width * 2/3  # ~16.67mm
        trapezium_top = trapezium_base * 0.6  # arbitrary, smaller than base
        trapezium_leg = trapezium_base * 0.1  # ~1.67mm
        trapezium_height = trapezium_leg * math.sin(math.radians(45))  # height from trig
    
        # Create and extrude rectangle
        plate = cq.Workplane("XY").rect(rect_length, rect_width).extrude(extrude_height)
    
        # Create and extrude trapezium
        trapezium = (
            cq.Workplane("XY")
            .moveTo(-trapezium_base/2, 0)
            .lineTo(trapezium_base/2, 0)  # base
            .lineTo(trapezium_top/2, trapezium_height)  # right side
            .lineTo(-trapezium_top/2, trapezium_height)  # left side
            .close()  # connect back to start
            .extrude(extrude_height)
        )
    
        # Position trapezium on rectangle's edge (slightly right of center)
        # Place on the width side (Y-axis) with slight X offset
        offset_x = rect_length * 0.05  # 5% offset to right (more subtle)
        combined = (
            plate
            .union(
                trapezium.translate((
                    offset_x,  # slight right offset
                    -rect_width/2,  # align with edge
                    extrude_height/2  # center vertically
                ))
            )
        )
    
        return combined
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00670960/gpt_generated.stl')
