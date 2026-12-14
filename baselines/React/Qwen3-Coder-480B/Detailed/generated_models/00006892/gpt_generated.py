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
        # Define dimensions
        length = 1.5
        width = 0.52105
        height = 0.15789
        semi_circle_diameter = 1.701232
        semi_circle_radius = semi_circle_diameter / 2
    
        # Create the rectangular prism
        prism = cq.Workplane("XY").box(length, width, height)
    
        # Work on one of the longer faces (length x height) - let's use the top face (+Z)
        workplane = prism.faces(">Z").workplane(centerOption="CenterOfMass")
    
        # Draw semi-circle using fluent API
        # Start at the left side of the circle, arc to the right side, then close back to start
        semi_circle_wire = (
            workplane
            .moveTo(-semi_circle_radius, 0)
            .threePointArc((0, semi_circle_radius), (semi_circle_radius, 0))
            .lineTo(-semi_circle_radius, 0)
            .close()
        )
    
        # Cut the semi-circle through the prism
        result = semi_circle_wire.cutThruAll()
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00006892/gpt_generated.stl')
