import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        length       = 200.0   # very long
        outer_radius = 20.0    # outer radius
        inner_radius = 10.0    # medium inner radius (50% of outer)
    
        # --- Step 1: Create the outer solid cylinder ---
        outer = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .extrude(length)
        )
    
        # --- Debug: Step 1 ---
        bb = outer.val().BoundingBox()
        expected_vol_outer = math.pi * outer_radius**2 * length
        actual_vol_outer   = outer.val().Volume()
        print(f"[Step 1 - Outer Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Outer Cylinder] Expected BBox: x={2*outer_radius:.2f}, y={2*outer_radius:.2f}, z={length:.2f}")
        print(f"[Step 1 - Outer Cylinder] Volume: {actual_vol_outer:.4f} (expected: {expected_vol_outer:.4f})")
        print(f"[Step 1 - Outer Cylinder] Faces: {outer.faces().size()} (expected: 3 — top, bottom, curved)")
        print(f"[Step 1 - Outer Cylinder] {'PASS' if abs(bb.xlen - 2*outer_radius) < 0.01 and abs(bb.zlen - length) < 0.01 else 'MISMATCH: bounding box wrong'}")
        print(f"[Step 1 - Outer Cylinder] {'PASS' if abs(actual_vol_outer - expected_vol_outer) < 0.1 else 'MISMATCH: volume wrong'}")
    
        # --- Step 2: Cut the inner cylinder to make it hollow ---
        hollow = (
            outer
            .faces(">Z")
            .workplane()
            .circle(inner_radius)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = hollow.val().BoundingBox()
        expected_vol_hollow = math.pi * (outer_radius**2 - inner_radius**2) * length
        actual_vol_hollow   = hollow.val().Volume()
        print(f"\n[Step 2 - Hollow Cylinder] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Hollow Cylinder] Expected BBox: x={2*outer_radius:.2f}, y={2*outer_radius:.2f}, z={length:.2f}")
        print(f"[Step 2 - Hollow Cylinder] Volume: {actual_vol_hollow:.4f} (expected: {expected_vol_hollow:.4f})")
        print(f"[Step 2 - Hollow Cylinder] Faces: {hollow.faces().size()} (expected: 4 — top annulus, bottom annulus, outer curved, inner curved)")
        cyl_faces = hollow.faces("%Cylinder").size()
        print(f"[Step 2 - Hollow Cylinder] Cylindrical faces: {cyl_faces} (expected: 2 — outer and inner)")
        print(f"[Step 2 - Hollow Cylinder] {'PASS' if abs(bb2.xlen - 2*outer_radius) < 0.01 and abs(bb2.zlen - length) < 0.01 else 'MISMATCH: bounding box wrong'}")
        print(f"[Step 2 - Hollow Cylinder] {'PASS' if abs(actual_vol_hollow - expected_vol_hollow) < 0.5 else 'MISMATCH: volume wrong'}")
        print(f"[Step 2 - Hollow Cylinder] {'PASS' if cyl_faces == 2 else 'MISMATCH: cylindrical face count wrong'}")
    
        # --- Step 3: Verify the hollow center (point inside the bore should be outside the solid) ---
        center_point = (0, 0, length / 2)   # center of the bore
        is_inside = hollow.val().isInside(center_point)
        print(f"\n[Step 3 - Hollow Check] Point at bore center {center_point} isInside solid: {is_inside}")
        print(f"[Step 3 - Hollow Check] {'PASS' if not is_inside else 'MISMATCH: bore center should be outside solid'}")
    
        wall_point = (outer_radius * 0.75, 0, length / 2)  # mid-wall point
        is_wall_inside = hollow.val().isInside(wall_point)
        print(f"[Step 3 - Wall Check] Point in wall {wall_point} isInside solid: {is_wall_inside}")
        print(f"[Step 3 - Wall Check] {'PASS' if is_wall_inside else 'MISMATCH: wall point should be inside solid'}")
    
        result = hollow
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Bounding box
        bb_f = result.val().BoundingBox()
        assert abs(bb_f.xlen - 2 * outer_radius) < TOL, \
            f"X extent: expected {2*outer_radius:.2f}, got {bb_f.xlen:.4f}"
        assert abs(bb_f.ylen - 2 * outer_radius) < TOL, \
            f"Y extent: expected {2*outer_radius:.2f}, got {bb_f.ylen:.4f}"
        assert abs(bb_f.zlen - length) < TOL, \
            f"Z extent (length): expected {length:.2f}, got {bb_f.zlen:.4f}"
    
        # Volume
        expected_vol = math.pi * (outer_radius**2 - inner_radius**2) * length
        actual_vol   = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.4f}, got {actual_vol:.4f}"
    
        # Face counts
        total_faces = result.faces().size()
        assert total_faces == 4, \
            f"Total faces: expected 4 (top annulus, bottom annulus, outer cyl, inner cyl), got {total_faces}"
    
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count == 2, \
            f"Cylindrical faces: expected 2 (outer + inner), got {cyl_face_count}"
    
        plane_face_count = result.faces("%Plane").size()
        assert plane_face_count == 2, \
            f"Planar faces: expected 2 (top + bottom annuli), got {plane_face_count}"
    
        # Hollow check — bore center must be outside the solid
        bore_center = (0.0, 0.0, length / 2.0)
        assert not result.val().isInside(bore_center), \
            f"Bore center {bore_center} should be outside the solid (hollow), but isInside returned True"
    
        # Wall check — mid-wall point must be inside the solid
        wall_mid = (outer_radius * 0.75, 0.0, length / 2.0)
        assert result.val().isInside(wall_mid), \
            f"Wall midpoint {wall_mid} should be inside the solid, but isInside returned False"
    
        # Symmetry — center of mass should be at (0, 0, length/2)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x:.4f}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y:.4f}"
        assert abs(com.z - length / 2.0) < TOL, \
            f"Center of mass Z: expected {length/2.0:.2f}, got {com.z:.4f}"
    
        print("\n[Final Verification] All assertions passed. Hollow cylinder model is correct.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00008138/gpt_generated.stl')
