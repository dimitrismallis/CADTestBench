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
        sq = 40.0          # square side length
        h = 6.0            # square extrusion height (slight)
        wall = 1.6         # wall thickness for hollowing (keep top, open bottom)
    
        # Center bottom boss
        boss_r = 4.2
        boss_h = h - 0.7   # slightly less than square height
    
        # Four top bosses near corners
        small_r = 3.5      # slightly smaller than first circle
        small_h = h - 0.5  # slightly less than square height
        inset = 8.0        # distance from each edge to place corner bosses
    
        # --- Base: square, slightly extruded ---
        base = cq.Workplane("XY").rect(sq, sq).extrude(h)
    
        # --- Hollow inside WITHOUT removing the top: remove bottom face then shell inward ---
        hollow = base.faces("<Z").shell(-wall)
    
        # --- Bottom-centered small circle (boss) extruded up from the bottom ---
        center_boss = (
            hollow
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .circle(boss_r)
            .extrude(boss_h)
        )
    
        # --- Four symmetric circles on top near corners ---
        pts = [
            ( sq/2 - inset,  sq/2 - inset),
            (-sq/2 + inset,  sq/2 - inset),
            (-sq/2 + inset, -sq/2 + inset),
            ( sq/2 - inset, -sq/2 + inset),
        ]
    
        result = (
            center_boss
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .circle(small_r)
            .extrude(small_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00852000/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00852000/gpt_generated.step')
