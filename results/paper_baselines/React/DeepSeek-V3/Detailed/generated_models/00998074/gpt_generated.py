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
        # Define all parameters from the prompt
        circle_diameter = 0.358436
        rect_width = 0.052367  # Thin stem width
        rect_length = 0.592709  # Stem thickness
        rect_height = 7 * rect_width  # Height is ~7x width
        overlap = 0.02193
        hole_diameter = 0.052367
        hole_offset = 0.048552
        extrude_depth = 0.029536
    
        # Calculate positions
        circle_radius = circle_diameter / 2
        rect_start_y = -circle_radius + overlap
    
        # Create base circle and extrude
        base = (
            cq.Workplane("XY")
            .circle(circle_radius)
            .extrude(extrude_depth)
        )
    
        # Create stem and extrude
        stem = (
            cq.Workplane("XY")
            .rect(rect_length, rect_height, centered=(True, False))
            .translate((0, rect_start_y))
            .extrude(extrude_depth)
        )
    
        # Combine circle and stem
        result = base.union(stem)
    
        # Add hole near top of stem
        hole_pos = rect_start_y + rect_height - hole_offset
        result = (
            result.faces(">Z")
            .workplane()
            .moveTo(0, hole_pos)
            .hole(hole_diameter, extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00998074/gpt_generated.stl')
