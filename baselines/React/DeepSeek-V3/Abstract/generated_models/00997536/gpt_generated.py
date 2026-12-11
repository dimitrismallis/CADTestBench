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
        cylinder_radius = 20  # mm
        cylinder_height = 30  # mm
        hole_size_ratio = 0.6  # Octagon size relative to cylinder
        fillet_radius = 1.0   # mm for edge smoothing
    
        # Create the main cylinder
        cylinder = (
            cq.Workplane("XY")
            .circle(cylinder_radius)
            .extrude(cylinder_height)
        )
    
        # Add octagonal hole with fillet
        result = (
            cylinder
            .faces(">Z")
            .workplane()
            .polygon(8, cylinder_radius * 2 * hole_size_ratio)  # Diameter = 60% of cylinder
            .cutThruAll()
            .edges("|Z")  # Select vertical edges of the hole
            .fillet(fillet_radius)  # Smooth the edges
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00997536/gpt_generated.stl')
