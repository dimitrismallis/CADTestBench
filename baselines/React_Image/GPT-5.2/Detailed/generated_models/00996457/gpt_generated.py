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
        r_big = 0.489821
        r_small = 0.319623
        dx = 0.260308
        height = 0.006808
    
        c1 = (-dx / 2.0, 0.0)
        c2 = ( dx / 2.0, 0.0)
    
        # Build a single unified solid by unioning two extruded cylinders
        s1 = cq.Workplane("XY").center(*c1).circle(r_big).extrude(height)
        s2 = cq.Workplane("XY").center(*c2).circle(r_big).extrude(height)
        solid = s1.union(s2)
    
        # Cut the two smaller cylinders through all to form holes
        cut1 = cq.Workplane("XY").center(*c1).circle(r_small).extrude(height * 3)
        cut2 = cq.Workplane("XY").center(*c2).circle(r_small).extrude(height * 3)
        solid = solid.cut(cut1.union(cut2))
    
        return solid
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00996457/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00996457/gpt_generated.step')
