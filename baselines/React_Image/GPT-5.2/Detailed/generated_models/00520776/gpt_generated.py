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
        # Parameters (units as provided)
        height = 0.381001
        outer_diameter = 1.5
        hole_diameter = 0.060198
    
        outer_r = outer_diameter / 2.0
        hole_r = hole_diameter / 2.0
    
        # Outer cylinder: draw circle then positive extrude
        result = (
            cq.Workplane("XY")
            .circle(outer_r)
            .extrude(height)
            # Inner hole: draw center circle then negative extrude (cut)
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .circle(hole_r)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520776/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520776/gpt_generated.step')
