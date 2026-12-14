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
        circle_radius = 10
        rect_width = 3
        rect_height = rect_width * 7  # 7 times the width
        hole_radius = 1
        extrude_depth = 2
    
        # Create sketch
        s = cq.Sketch()
    
        # Add circle (thermometer bulb)
        s = s.circle(circle_radius)
    
        # Add rectangle (thermometer stem) touching the circle at bottom
        # Position it so the bottom edge touches the bottom of the circle
        # The bottom of the circle is at y = -circle_radius
        # The rectangle should have its bottom at y = -circle_radius
        # and extend upward
        s = s.rect(rect_width, rect_height, mode='a').moved(
            cq.Location((0, -circle_radius + rect_height/2, 0))
        )
    
        # Add hole near the top of the rectangle
        # Position it near the top of the rectangle
        hole_y_pos = (-circle_radius + rect_height) - 2  # 2mm from top of rectangle
        s = s.circle(hole_radius, mode='s').moved(
            cq.Location((0, hole_y_pos, 0))
        )
    
        # Extrude the sketch
        result = cq.Workplane("XY").placeSketch(s).extrude(extrude_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00998074/gpt_generated.stl')
