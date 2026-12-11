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
        trap_base = rect_width  # 10mm to match rectangle's shorter edge
        trap_top = 6
        trap_height = 8
    
        # Create rectangle sketch
        rectangle = cq.Sketch().rect(rect_length, rect_width)
    
        # Create trapezium sketch using polygon method for simplicity
        # For an isosceles trapezium with base=10, top=6, height=8
        # Points: left base (-5,0), right base (5,0), right top (3,8), left top (-3,8)
        trapezium_points = [
            (-trap_base/2, 0),
            (trap_base/2, 0),
            (trap_top/2, trap_height),
            (-trap_top/2, trap_height)
        ]
        trapezium = cq.Sketch().polygon(trapezium_points)
    
        # Position trapezium so its base connects to the top of the rectangle
        # Rectangle is centered at origin, so its top edge is at y=rect_width/2 = 5
        # We need to move trapezium up so its base (at y=0 in its local coords) aligns with y=5
        trapezium_positioned = trapezium.moved(cq.Location(cq.Vector(0, rect_width/2, 0)))
    
        # Combine the sketches
        combined_profile = rectangle.face(trapezium_positioned, mode="a")
    
        # Extrude the profile
        result = cq.Workplane("XY").placeSketch(combined_profile).extrude(5)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00670457/gpt_generated.stl')
