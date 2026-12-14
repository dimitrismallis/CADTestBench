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
        height = 0.010714
        outer_diameter = 1.5
        inner_diameter = outer_diameter - 0.342858
        hole_diameter = 0.105429
    
        # Calculate positions for holes
        hole_radius = (outer_diameter/2) - ((outer_diameter - inner_diameter)/4)
        angles = [0, 120, 240]  # 120 degrees apart for triangular pattern
    
        # Create ring
        ring = (
            cq.Workplane("XY")
            .cylinder(height, outer_diameter/2)
            .faces(">Z")
            .workplane()
            .hole(inner_diameter)
        )
    
        # Add holes in triangular pattern (through entire thickness)
        for angle in angles:
            x = hole_radius * math.cos(math.radians(angle))
            y = hole_radius * math.sin(math.radians(angle))
            ring = (
                ring.faces(">Z")
                .workplane()
                .center(x, y)
                .circle(hole_diameter/2)
                .cutThruAll()
            )
    
        # Rotate -90 degrees around Z-axis
        final_result = ring.rotate((0, 0, 0), (0, 0, 1), -90)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00521000/gpt_generated.stl')
