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
        outer_radius = 20.0  # mm
        inner_radius = 10.0  # mm (medium-sized inner radius)
        height = 100.0       # mm (long cylinder)
    
        # Calculate wall thickness
        wall_thickness = outer_radius - inner_radius
    
        # Create a solid cylinder and then shell it to make it hollow
        hollow_cylinder = (
            cq.Workplane("XY")
            .cylinder(height, outer_radius)
            .faces(">Z")  # Select the top face to open the shell
            .shell(wall_thickness)
        )
    
        return hollow_cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00008138/gpt_generated.stl')
