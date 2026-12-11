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
        L = 0.74999   # X length
        W = 0.73843   # Y width
        H = 0.11078   # Z height
        R = 0.038     # fillet radius
        TOL = 0.01
    
        # --- Step 1: Create base rectangular prism (centered) ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Fillet edges ---
        # Fillet all edges to soften corners/edges; limited by smallest dimension.
        result = result.edges().fillet(R)
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box should remain the original extents because fillets remove material only
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Should be one solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Center of mass should be near origin due to symmetry (centered box + uniform fillets)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6 and abs(com.y) < 1e-6 and abs(com.z) < 1e-6, \
            f"Center of mass: expected near (0,0,0), got ({com.x},{com.y},{com.z})"
    
        # Filleting should introduce cylindrical faces (at least along edges)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces > 0, f"Cylindrical faces: expected >0 due to fillets, got {cyl_faces}"
    
        # Volume should be less than the sharp box volume, but not drastically smaller
        sharp_vol = L * W * H
        vol = solid.Volume()
        assert vol < sharp_vol, f"Volume: expected < sharp box volume {sharp_vol}, got {vol}"
        assert vol > 0.6 * sharp_vol, f"Volume: expected > 60% of sharp volume {0.6*sharp_vol}, got {vol}"
    
        # Top and bottom planar faces should still exist
        top_faces = result.faces(">Z").faces("%Plane").size()
        bot_faces = result.faces("<Z").faces("%Plane").size()
        assert top_faces == 1, f"Top planar faces: expected 1, got {top_faces}"
        assert bot_faces == 1, f"Bottom planar faces: expected 1, got {bot_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00521969/gpt_generated.stl')
