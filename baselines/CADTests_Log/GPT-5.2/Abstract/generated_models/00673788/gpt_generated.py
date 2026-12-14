import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        L = 100.0          # square side length (large)
        T = 5.0            # slight extrusion thickness
        tri_leg_x = 40.0   # triangle leg along -X from the bottom-right corner
        tri_leg_y = 60.0   # triangle leg along +Y from the bottom-right corner
    
        TOL = 1e-2
    
        # --- Step 1: Base square plate (thin box) ---
        result = cq.Workplane("XY").box(L, L, T, centered=True)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_vol1 = L * L * T
        print("[Step 1 - Base plate]")
        print(f"  BoundingBox (xlen,ylen,zlen) = ({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}) | expected ({L:.2f}, {L:.2f}, {T:.2f})")
        print(f"  Volume = {vol1:.2f} | expected {expected_vol1:.2f}")
        print(f"  Faces count = {result.faces().size()} | expected 6")
        print(f"  PASS dims? {abs(bb1.xlen-L)<TOL and abs(bb1.ylen-L)<TOL and abs(bb1.zlen-T)<TOL}")
        print(f"  PASS volume? {abs(vol1-expected_vol1)/expected_vol1 < 1e-6}")
    
        # --- Step 2: Cut out a right-triangle from bottom-right corner (max X, min Y) ---
        # Define the bottom-right corner of the square in XY:
        # since centered=True, square spans x,y in [-L/2, +L/2]
        x_corner = L / 2.0
        y_corner = -L / 2.0
    
        # Triangle points (CCW):
        # A: right-angle corner at square corner (bottom-right)
        # B: along -X from A
        # C: along +Y from A
        A = (x_corner, y_corner)
        B = (x_corner - tri_leg_x, y_corner)
        C = (x_corner, y_corner + tri_leg_y)
    
        result = (
            result
            .faces(">Z").workplane()
            .moveTo(*A).lineTo(*B).lineTo(*C).close()
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        tri_area = 0.5 * tri_leg_x * tri_leg_y
        expected_removed = tri_area * T
        expected_vol2 = expected_vol1 - expected_removed
    
        print("[Step 2 - Triangle cutout]")
        print(f"  BoundingBox (xlen,ylen,zlen) = ({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) | expected unchanged ({L:.2f}, {L:.2f}, {T:.2f})")
        print(f"  Volume = {vol2:.2f} | expected {expected_vol2:.2f} (base - triangular prism)")
        print(f"  Faces count = {result.faces().size()} (note: should be > 6 due to cut faces)")
        print(f"  Planar faces = {result.faces('%Plane').size()} (should be all faces here)")
        print(f"  Cylindrical faces = {result.faces('%Cylinder').size()} | expected 0")
        pass_bb = (abs(bb2.xlen - L) < TOL and abs(bb2.ylen - L) < TOL and abs(bb2.zlen - T) < TOL)
        pass_vol = (abs(vol2 - expected_vol2) / expected_vol2 < 0.01)
        print(f"  PASS bbox unchanged? {pass_bb}")
        print(f"  PASS volume? {pass_vol}")
    
        # --- Final object verification ---
        final_solid = result.val()
        bb = final_solid.BoundingBox()
    
        # Overall dimensions must remain the original square plate size
        assert abs(bb.xlen - L) < TOL, f"X size expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - L) < TOL, f"Y size expected {L}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Z size expected {T}, got {bb.zlen}"
    
        # Ensure it's still a single solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Volume check against analytic triangular prism removal
        vol = final_solid.Volume()
        expected_vol = expected_vol2
        assert abs(vol - expected_vol) / expected_vol < 0.01, f"Volume expected ~{expected_vol:.3f}, got {vol:.3f}"
    
        # No cylindrical faces should exist (only planar faces from box and planar cut)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Expected 0 cylindrical faces, got {cyl_faces}"
    
        # Sanity: the removed corner point should now be outside the solid slightly inside the removed region
        # Pick a point slightly inside the triangle region (offset inward from corner along -X and +Y)
        test_pt_removed = (x_corner - tri_leg_x * 0.25, y_corner + tri_leg_y * 0.25, 0.0)
        assert not final_solid.isInside(test_pt_removed, tolerance=1e-6), f"Expected point {test_pt_removed} to be in cutout (outside solid), but it is inside."
    
        # And a point in the opposite corner should remain inside
        test_pt_kept = (-L/2 + 5.0, L/2 - 5.0, 0.0)
        assert final_solid.isInside(test_pt_kept, tolerance=1e-6), f"Expected point {test_pt_kept} to be inside solid, but it is outside."
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00673788/gpt_generated.stl')
