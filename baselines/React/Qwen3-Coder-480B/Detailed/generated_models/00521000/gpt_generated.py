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
        height = 0.010714
        outer_diameter = 1.5
        inner_diameter = outer_diameter - 0.342858  # 1.157142
    
        # Calculate hole placement radius
        hole_radius = outer_diameter/2 - (outer_diameter - inner_diameter)/4  # 0.6642855
    
        # Hole diameter
        hole_diameter = 0.105429
    
        # Create the ring
        ring = cq.Workplane("XY").circle(outer_diameter/2).circle(inner_diameter/2).extrude(height)
    
        # Create positions for 3 holes in triangular formation
        angles = [0, 120, 240]  # degrees
        hole_positions = []
        for angle in angles:
            rad = math.radians(angle)
            x = hole_radius * math.cos(rad)
            y = hole_radius * math.sin(rad)
            hole_positions.append((x, y))
    
        # Create the holes
        ring_with_holes = ring.faces(">Z").workplane().pushPoints(hole_positions).hole(hole_diameter)
    
        # Rotate the final object by -90 degrees around Z-axis
        final_result = ring_with_holes.rotate((0, 0, 0), (0, 0, 1), -90)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00521000/gpt_generated.stl')
