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
        # --- Parameters (units as given) ---
        s1 = 1.15342
        h1 = 0.249723
    
        s2 = 0.865066
        h2 = 0.199778
    
        s3 = 0.576711
        h3 = 0.099889
    
        tri_R = 0.228054   # effective radius ~ circumradius
        h4 = 0.079911
    
        # Regular hexagon: circumradius R = side length s
        hex1_d = 2.0 * s1
        hex2_d = 2.0 * s2
        hex3_d = 2.0 * s3
    
        # Triangle: CadQuery polygon uses circumdiameter (2*R)
        tri_d = 2.0 * tri_R
    
        # Small, distinct rotations (degrees) to avoid vertex alignment between tiers
        rot2 = 7.0
        rot3 = 19.0
        rot4 = 33.0
    
        # --- Model ---
        result = (
            cq.Workplane("XY")
            .polygon(6, hex1_d)
            .extrude(h1)
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .transformed(rotate=cq.Vector(0, 0, rot2))
            .polygon(6, hex2_d)
            .extrude(h2)
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .transformed(rotate=cq.Vector(0, 0, rot3))
            .polygon(6, hex3_d)
            .extrude(h3)
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .transformed(rotate=cq.Vector(0, 0, rot4))
            .polygon(3, tri_d)
            .extrude(h4)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00853706/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00853706/gpt_generated.step')
