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
        # --- Input polyline points (given in meters) ---
        pts_m = [
            (-0.05430806,  0.05735744),
            (-0.05430806, -0.05851911),
            (-0.04704762, -0.05851911),
            (-0.03833510, -0.00217813),
            ( 0.00232334, -0.00217813),
            ( 0.01161670, -0.06200412),
            ( 0.01742505, -0.06200412),
            ( 0.01452087,  0.01030982),
            (-0.02875133,  0.01030982),
            (-0.04501470,  0.05735744),
            (-0.05430806,  0.05735744),
        ]
    
        # Convert meters -> mm for CadQuery
        pts = [(x * 1000.0, y * 1000.0) for x, y in pts_m]
    
        extrude_h = 0.1016 * 1000.0  # 0.1016 m -> 101.6 mm
        scale_factor = 7.38186180173805
    
        # Build profile and extrude
        bench = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(extrude_h)
        )
    
        # Scale about origin (uniform)
        bench = bench.val().scale(scale_factor)
        bench = cq.Workplane("XY").newObject([bench])
    
        # Rotate -90° about X, then -90° about Z (about global origin)
        bench = bench.rotate((0, 0, 0), (1, 0, 0), -90)
        bench = bench.rotate((0, 0, 0), (0, 0, 1), -90)
    
        return bench
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00037135/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00037135/gpt_generated.step')
