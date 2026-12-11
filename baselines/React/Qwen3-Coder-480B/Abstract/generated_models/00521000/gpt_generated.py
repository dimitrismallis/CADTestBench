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
        ring_outer_radius = 15  # Outer radius of the ring
        ring_inner_radius = 10   # Inner radius of the ring
        ring_height = 3         # Height/thickness of the ring
    
        ring_width = ring_outer_radius - ring_inner_radius  # Width of the ring
    
        hole_diameter = ring_width / 2  # Hole diameter smaller than ring width
        hole_radius = hole_diameter / 2
    
        # Create ring using difference of cylinders
        outer_cylinder = cq.Workplane("XY").circle(ring_outer_radius).extrude(ring_height)
        inner_cylinder = cq.Workplane("XY").circle(ring_inner_radius).extrude(ring_height)
        ring = outer_cylinder.cut(inner_cylinder)
    
        # Position three holes in triangular formation
        hole_positions = []
        for i in range(3):
            angle = i * 120  # 120 degrees apart for triangular arrangement
            rad_angle = math.radians(angle)
            # Position holes at mid-radius of the ring
            x = (ring_outer_radius + ring_inner_radius) / 2 * math.cos(rad_angle)
            y = (ring_outer_radius + ring_inner_radius) / 2 * math.sin(rad_angle)
            hole_positions.append((x, y))
    
        # Create holes
        result = ring
        for pos in hole_positions:
            result = result.faces(">Z").workplane().pushPoints([pos]).hole(hole_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00521000/gpt_generated.stl')
