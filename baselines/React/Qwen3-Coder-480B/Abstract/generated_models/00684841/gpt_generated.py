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
        outer_radius = 20
        inner_radius = 15
        angle = 60  # degrees for the sector
        height = 10
    
        # Create the outer sector using polygon approximation
        # A sector can be approximated with a polygon with many sides
        # For a 60-degree sector, we'll use a portion of a polygon
    
        # Create points for the outer sector
        points_outer = [(0, 0)]  # Center point
    
        # Add points along the arc
        num_points = 20
        for i in range(num_points + 1):
            a = math.radians(i * angle / num_points)
            points_outer.append((outer_radius * math.cos(a), outer_radius * math.sin(a)))
    
        # Create the outer sector sketch
        outer_sector = cq.Sketch().polygon(points_outer)
    
        # Extrude the outer sector to create the base solid
        base = cq.Workplane("XY").placeSketch(outer_sector).extrude(height)
    
        # Create points for the inner sector
        points_inner = [(0, 0)]  # Center point
    
        # Add points along the arc
        for i in range(num_points + 1):
            a = math.radians(i * angle / num_points)
            points_inner.append((inner_radius * math.cos(a), inner_radius * math.sin(a)))
    
        # Create the inner sector sketch
        inner_sector = cq.Sketch().polygon(points_inner)
    
        # Cut the inner sector through the entire base to create the hollow effect
        result = base.faces(">Z").workplane().placeSketch(inner_sector).cutThruAll()
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00684841/gpt_generated.stl')
