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
        # Create a sketch with a circle
        circle_radius = 20
        s = cq.Sketch().circle(circle_radius)
    
        # Create an isosceles trapezoid to cut out from the top
        trapezoid_width_top = 6
        trapezoid_width_bottom = 10
        trapezoid_height = 8
    
        # Create trapezoid and position it at the top of the circle
        # Position it so that the center of the trapezoid aligns with the top of the circle
        trapezoid_y_position = circle_radius - trapezoid_height/3  # Adjust to position at top
    
        trap_sketch = (
            cq.Sketch()
            .trapezoid(trapezoid_width_top, trapezoid_width_bottom, trapezoid_height)
            .moved(cq.Location(cq.Vector(0, trapezoid_y_position)))
        )
    
        # Subtract the trapezoid from the circle
        s = s.face(trap_sketch, mode="s")
    
        # Extrude the sketch
        height = 15
        result = cq.Workplane("XY").placeSketch(s).extrude(height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00681831/gpt_generated.stl')
