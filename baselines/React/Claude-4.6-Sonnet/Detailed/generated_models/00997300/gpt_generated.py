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
        # Main cylinder: height=0.375, diameter=1.5
        height = 0.375
        diameter = 1.5
    
        # Central hole diameter
        central_hole_dia = 0.1875
    
        # Small holes
        small_hole_dia = 0.1125
        small_hole_offset = 0.24375  # distance from center
    
        # Create the main cylinder
        result = cq.Workplane("XY").cylinder(height, diameter / 2)
    
        # Add central hole through the cylinder
        result = result.faces(">Z").workplane().hole(central_hole_dia)
    
        # Add three smaller holes arranged in a triangular formation (120° apart)
        # Calculate positions for the three holes
        angles = [0, 120, 240]  # degrees
        points = [
            (small_hole_offset * math.cos(math.radians(a)),
             small_hole_offset * math.sin(math.radians(a)))
            for a in angles
        ]
    
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints(points)
            .hole(small_hole_dia)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00997300/gpt_generated.stl')
