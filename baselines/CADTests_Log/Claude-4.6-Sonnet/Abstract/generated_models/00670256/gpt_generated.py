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
        outer_length = 40.0   # X dimension
        outer_width  = 30.0   # Y dimension
        height       = 20.0   # Z dimension (pipe length)
        wall_thick   = 4.0    # wall thickness
    
        inner_length = outer_length - 2 * wall_thick   # 32.0
        inner_width  = outer_width  - 2 * wall_thick   # 22.0
    
        # --- Step 1: Create the outer rectangular solid ---
        result = cq.Workplane("XY").box(outer_length, outer_width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = outer_length * outer_width * height
        face_count = result.faces().size()
        print(f"[Step 1 - Outer box] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Outer box] Expected:    x={outer_length:.2f}, y={outer_width:.2f}, z={height:.2f}")
        print(f"[Step 1 - Outer box] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Outer box] Faces: {face_count} (expected: 6)")
        print(f"[Step 1 - Outer box] {'PASS' if abs(bb.xlen - outer_length) < 0.01 and abs(bb.ylen - outer_width) < 0.01 and abs(bb.zlen - height) < 0.01 and face_count == 6 else 'MISMATCH'}")
    
        # --- Step 2: Cut the inner rectangular channel through the full height ---
        # Select the top face, place a workplane, draw the inner rectangle, cut through all
        result = (
            result
            .faces(">Z").workplane()
            .rect(inner_length, inner_width)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        outer_vol = outer_length * outer_width * height
        inner_vol  = inner_length * inner_width * height
        expected_vol = outer_vol - inner_vol
        face_count = result.faces().size()
        cyl_faces  = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Inner cut] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Inner cut] Expected:    x={outer_length:.2f}, y={outer_width:.2f}, z={height:.2f}")
        print(f"[Step 2 - Inner cut] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 2 - Inner cut] Total faces: {face_count}")
        print(f"[Step 2 - Inner cut] Planar faces: {plane_faces} (expected: 8 — top, bottom, 4 outer walls, 4 inner walls... actually 10)")
        print(f"[Step 2 - Inner cut] Cylindrical faces: {cyl_faces} (expected: 0)")
        # A rectangular pipe has: top ring face, bottom ring face, 4 outer side faces, 4 inner side faces = 10
        print(f"[Step 2 - Inner cut] {'PASS' if abs(bb.xlen - outer_length) < 0.01 and abs(bb.ylen - outer_width) < 0.01 and abs(bb.zlen - height) < 0.01 else 'MISMATCH: bounding box wrong'}")
        print(f"[Step 2 - Inner cut] Volume check: {'PASS' if abs(vol - expected_vol) < 0.1 else 'MISMATCH: volume wrong'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box must match outer dimensions
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - outer_length) < TOL, f"X dim: expected {outer_length}, got {bb.xlen}"
        assert abs(bb.ylen - outer_width)  < TOL, f"Y dim: expected {outer_width}, got {bb.ylen}"
        assert abs(bb.zlen - height)       < TOL, f"Z dim: expected {height}, got {bb.zlen}"
    
        # Volume: outer box minus inner channel
        outer_vol    = outer_length * outer_width * height
        inner_vol    = inner_length * inner_width * height
        expected_vol = outer_vol - inner_vol
        actual_vol   = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
    
        # No cylindrical faces (all walls are flat/planar)
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Planar faces: 10 total
        # (top annular face, bottom annular face, 4 outer side faces, 4 inner side faces)
        plane_count = result.faces("%Plane").size()
        assert plane_count == 10, \
            f"Planar faces: expected 10, got {plane_count}"
    
        # The pipe is hollow: a point at the center (0,0,0) should be OUTSIDE the solid
        solid_shape = result.val()
        center_point = (0.0, 0.0, 0.0)
        assert not solid_shape.isInside(center_point), \
            "Center point (0,0,0) should be outside (inside the hollow channel), but isInside returned True"
    
        # A point inside the wall material should be INSIDE the solid
        # e.g., at x = outer_length/2 - wall_thick/2 (middle of right wall), y=0, z=0
        wall_point = (outer_length / 2 - wall_thick / 2, 0.0, 0.0)
        assert solid_shape.isInside(wall_point), \
            f"Wall point {wall_point} should be inside the solid material, but isInside returned False"
    
        # Top and bottom faces exist (pipe is open at both ends)
        top_faces    = result.faces(">Z").size()
        bottom_faces = result.faces("<Z").size()
        assert top_faces    >= 1, f"Expected at least 1 top face, got {top_faces}"
        assert bottom_faces >= 1, f"Expected at least 1 bottom face, got {bottom_faces}"
    
        print("\n[Final verification] ALL ASSERTIONS PASSED")
        print(f"  Outer: {outer_length} x {outer_width} x {height} mm")
        print(f"  Inner: {inner_length} x {inner_width} mm (wall thickness: {wall_thick} mm)")
        print(f"  Volume: {actual_vol:.2f} mm³")
        print(f"  Planar faces: {plane_count}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00670256/gpt_generated.stl')
