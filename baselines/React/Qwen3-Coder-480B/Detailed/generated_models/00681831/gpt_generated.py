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
        diameter = 0.955953
        width = 0.295686
        trapezium_base = 0.163062
        trapezium_top = trapezium_base
        offset = 0.698688
        trapezium_height = diameter - offset  # 0.955953 - 0.698688 = 0.257265
        translation_z = -0.272116
    
        # Create the main circle
        circle_sketch = cq.Sketch().circle(diameter / 2)
    
        # Create the trapezium sketch and position it at the top of the circle
        # Position so that the top of the trapezium aligns with the top of the circle
        trapezium_y_position = (diameter / 2) - (trapezium_height / 2)
        trapezium_sketch = (
            cq.Sketch()
            .trapezoid(trapezium_base, trapezium_height, 90)
            .moved(cq.Location(cq.Vector(0, trapezium_y_position, 0)))
        )
    
        # Create the final sketch by subtracting the trapezium from the circle
        sketch = circle_sketch.face(trapezium_sketch, mode="s")
    
        # Extrude the sketch to create the cylinder
        cylinder = cq.Workplane("XY").placeSketch(sketch).extrude(width)
    
        # Translate the cylinder to its final position
        result = cylinder.translate((0, width / 2, translation_z))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00681831/gpt_generated.stl')
