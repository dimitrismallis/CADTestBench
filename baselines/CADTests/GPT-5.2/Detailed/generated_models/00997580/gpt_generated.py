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
        # Units: treat given "units" as mm for CadQuery numeric inputs.
    
        # --- Parameters ---
        L = 1.125
        W = 1.5
        H = 0.06
    
        slot_L = 0.3825
        slot_W = 0.7575
        slot_D = 0.03  # must be < H
    
        assert slot_D < H, "Slot depth must be less than base height"
    
        # --- Step 1: Sketch large rectangle on XY and extrude to base solid ---
        # Note: cq.Workplane("XY").rect(...).extrude(H) creates z in [0, H]
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Step 2: On top face, sketch smaller centered rectangle and cut pocket (slot) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(slot_L, slot_W)
            .cutBlind(-slot_D)  # cut downward from the top face
        )
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box checks
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - H) < TOL, f"Z max: expected {H}, got {bb.zmax}"
    
        # Pocket existence/depth checks via point containment
        # (Pocket is open to the top, so points inside pocket void are outside the solid.)
        z_top = H
        z_floor = H - slot_D
    
        pt_air = (0, 0, (z_top + z_floor) / 2.0)  # inside pocket void
        assert not solid.isInside(pt_air, tolerance=1e-7), (
            f"Pocket air check: expected point {pt_air} to be outside solid (in slot void), but it is inside"
        )
    
        pt_mat_below_floor = (0, 0, z_floor - 0.005)  # below pocket floor (still within slot XY)
        assert solid.isInside(pt_mat_below_floor, tolerance=1e-7), (
            f"Pocket floor check: expected point {pt_mat_below_floor} to be inside solid (below slot), but it is outside"
        )
    
        pt_mat_near_bottom = (0, 0, 0.005)
        assert solid.isInside(pt_mat_near_bottom, tolerance=1e-7), (
            f"Bottom material check: expected point {pt_mat_near_bottom} to be inside solid, but it is outside"
        )
    
        # Ensure not through-cut: material near the bottom must remain
        pt_not_thru = (0, 0, 1e-3)
        assert solid.isInside(pt_not_thru, tolerance=1e-7), (
            f"Non-through slot check: expected point {pt_not_thru} to be inside solid, but it is outside"
        )
    
        # Volume check: base volume minus slot volume (rectangular prism pocket)
        expected_vol = (L * W * H) - (slot_L * slot_W * slot_D)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 5e-4, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Face type sanity:
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        plane_faces = result.faces("%Plane").size()
        # Outer block: 6 planar faces. Pocket adds 4 wall faces + 1 floor face = 5 more => 11 total.
        expected_plane_faces = 11
        assert plane_faces == expected_plane_faces, (
            f"Planar face count: expected {expected_plane_faces}, got {plane_faces}"
        )
    
        # Symmetry / centering:
        # For a centered base rect and centered pocket, COM x,y should be ~0.
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL, f"COM XY: expected (0,0), got ({com.x},{com.y})"
        # Since we removed material near the top, COM.z should be < H/2 (but still > 0).
        assert com.z > 0, f"COM Z: expected > 0 (solid is in z=[0,H]), got {com.z}"
        assert com.z < H / 2, f"COM Z: expected < {H/2} due to top pocket, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00997580/gpt_generated.stl')
