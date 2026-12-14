import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        cyl_diameter = 0.988192
        cyl_radius = cyl_diameter / 2
        cyl_height = 0.75
    
        oct_diameter = 0.79436  # diameter of circumscribed circle for octagon
    
        # Create the cylinder
        result = (
            cq.Workplane("XY")
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        # Create the octagonal hole on the top face, cutting through all
        result = (
            result
            .faces(">Z")
            .workplane()
            .polygon(8, oct_diameter)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00997536/gpt_generated.stl')
