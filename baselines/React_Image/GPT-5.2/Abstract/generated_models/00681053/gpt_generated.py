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
        # --- Parameters ---
        page_w = 60.0
        page_h = 80.0
        thickness = 3.0
        dihedral = 140.0  # obtuse, between the two "pages"
    
        # Flat spread
        flat = cq.Workplane("XY").rect(2 * page_w, page_h).extrude(thickness)
    
        # Create a splitting workplane representing the hinge plane (YZ plane at x=0)
        hinge_plane = cq.Plane(origin=(0, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0))
        split_wp = cq.Workplane(hinge_plane)
    
        # Split using the workplane's plane (CadQuery split uses the current workplane)
        split = flat.copyWorkplane(split_wp).split(keepTop=True, keepBottom=True)
    
        solids = split.solids().vals()
        if len(solids) != 2:
            return flat
    
        left = min(solids, key=lambda s: s.BoundingBox().center.x)
        right = max(solids, key=lambda s: s.BoundingBox().center.x)
    
        # Rotate right half about hinge axis (Y axis through x=0)
        rot = 180.0 - dihedral
        right_rot = cq.Workplane("XY").newObject([right]).rotate((0, 0, 0), (0, 1, 0), rot)
    
        final = cq.Workplane("XY").newObject([left]).union(right_rot)
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00681053/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00681053/gpt_generated.step')
