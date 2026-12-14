import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        length = 80.0   # long dimension
        width  = 20.0   # short dimension
        height = 10.0   # extrusion height
        fillet_r = 5.0  # fillet radius for two corners
    
        # --- Step 1: Create a Sketch with a rectangle ---
        # Rectangle centered at origin: corners at (±40, ±10)
        # We will fillet the two corners on the +Y long edge: (+40,+10) and (-40,+10)
        print(f"[Step 1 - Sketch rect] Creating rectangle {length} x {width}")
        print(f"[Step 1 - Sketch rect] Fillet radius: {fillet_r} on two corners of +Y long edge")
    
        # --- Step 2: Fillet two corners on one longer edge (+Y side) ---
        # Use Sketch API: draw rect, reset selection, select vertices at max Y, fillet them
        s = (
            cq.Sketch()
            .rect(length, width)
            .reset()
            .vertices(">Y")   # selects the two vertices at max Y (top long edge corners)
            .fillet(fillet_r)
        )
    
        # --- Debug: Step 2 - Sketch with fillets ---
        # We can't call .size() on Sketch directly, so just confirm sketch was created
        print(f"[Step 2 - Fillet 2 corners] Sketch created with fillets on +Y corners")
        print(f"[Step 2 - Fillet 2 corners] PASS (no exception means sketch is valid)")
    
        # --- Step 3: Extrude the sketch ---
        result = cq.Workplane("XY").placeSketch(s).extrude(height)
    
        # --- Debug: Step 3 - Extrude ---
        bb = result.val().BoundingBox()
        print(f"[Step 3 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 3 - Extrude] Expected: x≈{length:.1f}, y≈{width:.1f}, z≈{height:.1f}")
        x_ok = abs(bb.xlen - length) < 0.5
        y_ok = abs(bb.ylen - width) < 0.5
        z_ok = abs(bb.zlen - height) < 0.5
        print(f"[Step 3 - Extrude] BBox X: {'PASS' if x_ok else 'MISMATCH'}")
        print(f"[Step 3 - Extrude] BBox Y: {'PASS' if y_ok else 'MISMATCH'}")
        print(f"[Step 3 - Extrude] BBox Z: {'PASS' if z_ok else 'MISMATCH'}")
    
        vol = result.val().Volume()
        # Volume = (rectangle area - 2 corner squares + 2 quarter circles) * height
        rect_area      = length * width
        corner_sq      = fillet_r * fillet_r
        quarter_circle = math.pi * fillet_r**2 / 4
        profile_area   = rect_area - 2 * corner_sq + 2 * quarter_circle
        expected_vol   = profile_area * height
        vol_ok = abs(vol - expected_vol) / expected_vol < 0.02
        print(f"[Step 3 - Extrude] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 3 - Extrude] Volume match: {'PASS' if vol_ok else 'MISMATCH'}")
    
        face_count = result.faces().size()
        cyl_count  = result.faces("%Cylinder").size()
        plane_count = result.faces("%Plane").size()
        print(f"[Step 3 - Extrude] Total faces: {face_count}")
        print(f"[Step 3 - Extrude] Cylindrical faces: {cyl_count} (expected: 2 for 2 fillets)")
        print(f"[Step 3 - Extrude] Planar faces: {plane_count}")
        print(f"[Step 3 - Extrude] Cyl face count: {'PASS' if cyl_count == 2 else 'MISMATCH'}")
    
        # Center of mass
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 3 - Extrude] Center of mass: x={com.x:.3f}, y={com.y:.3f}, z={com.z:.3f}")
        print(f"[Step 3 - Extrude] CoM X~0: {'PASS' if abs(com.x) < 0.5 else 'MISMATCH'}")
        print(f"[Step 3 - Extrude] CoM Z~{height/2}: {'PASS' if abs(com.z - height/2) < 0.5 else 'MISMATCH'}")
        print(f"[Step 3 - Extrude] CoM Y<0 (fillets on +Y): {'PASS' if com.y < 0 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.5  # mm tolerance for bounding box
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - length) < TOL, \
            f"X length: expected {length}, got {bb.xlen:.3f}"
        assert abs(bb.ylen - width) < TOL, \
            f"Y width: expected {width}, got {bb.ylen:.3f}"
        assert abs(bb.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb.zlen:.3f}"
    
        # Volume check (within 2%)
        vol = result.val().Volume()
        assert abs(vol - expected_vol) / expected_vol < 0.02, \
            f"Volume: expected ~{expected_vol:.2f}, got {vol:.2f}"
    
        # Two cylindrical faces from the two fillets
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, \
            f"Cylindrical faces: expected 2, got {cyl_faces}"
    
        # All faces should be either planar or cylindrical
        planar_faces = result.faces("%Plane").size()
        assert planar_faces + cyl_faces == face_count, \
            f"Face type mismatch: planar({planar_faces}) + cyl({cyl_faces}) != total({face_count})"
    
        # Symmetry: center of mass at x=0, z=height/2, y slightly negative
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < 0.5, \
            f"CoM X should be ~0, got {com.x:.3f}"
        assert abs(com.z - height / 2) < 0.5, \
            f"CoM Z should be ~{height/2}, got {com.z:.3f}"
        assert com.y < 0, \
            f"CoM Y should be slightly negative (fillets on +Y side), got {com.y:.3f}"
    
        print("[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00997681/gpt_generated.stl')
