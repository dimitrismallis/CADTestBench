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
        # Define parameters
        rect_length = 20
        rect_width = 10
        rect_height = 5
        hole_radius = 2
        slit_width = 0.1  # Very thin to simulate wire-cutter
    
        # Create base rectangle and extrude
        result = cq.Workplane("XY").rect(rect_length, rect_width).extrude(rect_height)
    
        # Create hole - position circle at center and cut through
        result = result.faces(">Z").workplane().circle(hole_radius).cutBlind(-rect_height)
    
        # Create slit from edge of hole to edge of rectangle
        # From top of hole (y = +hole_radius) to edge of rectangle (y = +rect_width/2)
        slit_length = rect_width/2 - hole_radius
    
        # Position slit starting from edge of hole
        # Start at y = hole_radius, extend to y = rect_width/2
        # So center of slit is at y = (hole_radius + rect_width/2)/2
        slit_center_y = (hole_radius + rect_width/2) / 2
    
        result = result.faces(">Z").workplane().center(0, slit_center_y).rect(slit_width, slit_length).cutBlind(-rect_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00034100/gpt_generated.stl')
