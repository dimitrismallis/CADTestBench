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
        door_L = 0.416808   # along X
        door_W = 0.033235   # along Y
        door_H = 0.75       # extrude along Z
    
        hinge_L = 0.211685  # intended "length" ~ half of door_L
        hinge_W = 0.065736  # intended "width"  ~ about half-ish of door dimensions (per prompt)
        hinge_H = 0.411987  # extrude thickness/height for hinge solid
    
        pad = 0.0065309     # padding from base of larger rectangle (in +Z)
    
        # --- Door: rectangle in XY, extruded in +Z, centered at origin ---
        door = (
            cq.Workplane("XY")
            .rect(door_L, door_W)
            .extrude(door_H)
        )
    
        # --- Hinge: rectangle sketched on YZ, extruded along +X ---
        # On the YZ plane, the sketch axes are: X->Y, Y->Z in global coordinates.
        # We'll map hinge dimensions as:
        #   - hinge_W along global Y
        #   - hinge_L along global Z
        # and extrude by hinge_H along global +X.
        hinge = (
            cq.Workplane("YZ")
            .rect(hinge_W, hinge_L)
            .extrude(hinge_H)  # extrudes normal to YZ => along +X
        )
    
        # Rotate hinge 90 degrees around global Z axis, about origin (same center as door)
        hinge = hinge.rotate((0, 0, 0), (0, 0, 1), 90)
    
        # Translate hinge so it connects to the door at one edge:
        # - Set hinge bottom to be at Z = pad (padding from base Z=0 of door)
        #   hinge Z extent is +/- hinge_L/2 around 0 before translation.
        dz = pad + hinge_L / 2.0
    
        # - Shift hinge in X so that its "near" X face touches the door's +X edge.
        #   After extrude along +X by hinge_H from the YZ plane at X=0, hinge spans X=[0, hinge_H].
        #   We want hinge's X=0 face to sit at door's +X face: X=door_L/2.
        dx = door_L / 2.0
    
        hinge = hinge.translate((dx, 0, dz))
    
        # Combine solids
        final_result = door.union(hinge)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00524912/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00524912/gpt_generated.step')
