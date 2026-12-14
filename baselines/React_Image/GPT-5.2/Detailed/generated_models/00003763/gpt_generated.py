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
        # Dimensions (units as provided)
        h1 = 0.248985
        d1 = 0.192096
    
        h2 = 0.220645
        d2 = 0.13302
    
        h3 = 0.070261
        d3 = 0.250707
    
        hole_d = 0.098666
    
        total_h = h1 + h2 + h3  # = 0.539891
    
        # Build stacked cylinders from Z=0 upward (not centered in Z)
        base = (
            cq.Workplane("XY")
            .circle(d1 / 2).extrude(h1)
            .faces(">Z").workplane()
            .circle(d2 / 2).extrude(h2)
            .faces(">Z").workplane()
            .circle(d3 / 2).extrude(h3)
        )
    
        # Centered through-hole for entire assembly
        result = (
            base.faces("<Z")
            .workplane(centerOption="CenterOfMass")
            .hole(hole_d, depth=total_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00003763/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00003763/gpt_generated.step')
