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
        # Parameters (units as given)
        h = 0.75
        od = 0.533654
        wall = 0.017308
    
        orad = od / 2.0
        irad = orad - wall
    
        pocket_d = 0.090144
        pocket_r = pocket_d / 2.0
        pocket_depth = 0.034616
    
        # Make the hollow cylinder as a tube, sitting on the XY plane (bottom at Z=0)
        tube = (
            cq.Workplane("XY")
            .circle(orad)
            .circle(irad)
            .extrude(h)  # ring extrusion
        )
    
        # Close the bottom with a cap disk (thickness chosen as wall thickness)
        cap = (
            cq.Workplane("XY")
            .circle(orad)
            .extrude(wall)  # bottom closure
        )
    
        part = tube.union(cap)
    
        # Cut the tiny shallow hollow circle (pocket) in the middle of the bottom
        part = (
            part
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .circle(pocket_r)
            .cutBlind(-pocket_depth)  # negative to cut upward from bottom face
        )
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00522355/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00522355/gpt_generated.step')
