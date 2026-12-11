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
        # --- Parameters (mm) ---
        cyl_radius = 20.0
        cyl_height = 30.0
    
        # Regular octagon sized by its circumradius (distance from center to vertex)
        oct_circumradius = 8.0
    
        # --- Model ---
        result = (
            cq.Workplane("XY")
            # Cylinder
            .circle(cyl_radius)
            .extrude(cyl_height)
            # Octagonal hole (cut)
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .polygon(8, 2 * oct_circumradius)  # polygon(nSides, diameter)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997536/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997536/gpt_generated.step')
