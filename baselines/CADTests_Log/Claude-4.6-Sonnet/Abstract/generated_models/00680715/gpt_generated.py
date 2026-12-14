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
        outer_radius = 10.0   # mm
        inner_radius = 6.0    # mm
        extrude_length = 30.0 # mm along X-axis
    
        # --- Step 1: Create the ring (annulus) profile on the YZ plane ---
        # We work on the YZ plane so that extrusion goes along X-axis.
        # Draw outer circle, then subtract inner circle to form the ring.
        ring_profile = (
            cq.Workplane("YZ")
            .circle(outer_radius)   # outer circle
            .circle(inner_radius)   # inner circle (creates a hole in the profile)
        )
    
        # --- Debug: Step 1 ---
        pending_wires = ring_profile.ctx.pendingWires
        print(f"[Step 1 - Ring Profile] Pending wires count: {len(pending_wires)} (expected: 2 — outer + inner)")
        print(f"[Step 1 - Ring Profile] {'PASS' if len(pending_wires) == 2 else 'MISMATCH: expected 2 pending wires'}")
    
        # --- Step 2: Extrude the ring profile along the X-axis ---
        result = ring_profile.extrude(extrude_length)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: x={extrude_length:.2f}, y={2*outer_radius:.2f}, z={2*outer_radius:.2f}")
        vol = result.val().Volume()
        expected_vol = math.pi * (outer_radius**2 - inner_radius**2) * extrude_length
        print(f"[Step 2 - Extrude] Volume: {vol:.4f} (expected: {expected_vol:.4f})")
        print(f"[Step 2 - Extrude] Volume match: {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # Face counts: a hollow cylinder (tube) has:
        # - 2 annular flat faces (front and back)
        # - 1 outer cylindrical face
        # - 1 inner cylindrical face
        # Total: 4 faces
        face_count = result.faces().size()
        cyl_face_count = result.faces("%Cylinder").size()
        plane_face_count = result.faces("%Plane").size()
        print(f"[Step 2 - Extrude] Total faces: {face_count} (expected: 4)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {cyl_face_count} (expected: 2 — inner + outer)")
        print(f"[Step 2 - Extrude] Planar faces: {plane_face_count} (expected: 2 — front + back annuli)")
        print(f"[Step 2 - Extrude] Face counts: {'PASS' if face_count == 4 and cyl_face_count == 2 and plane_face_count == 2 else 'MISMATCH'}")
    
        # Check bounding box center is at origin (symmetric)
        center = result.val().CenterOfBoundBox()
        print(f"[Step 2 - Extrude] BBox center: ({center.x:.4f}, {center.y:.4f}, {center.z:.4f})")
        print(f"[Step 2 - Extrude] Center at origin XY: {'PASS' if abs(center.y) < 0.01 and abs(center.z) < 0.01 else 'MISMATCH'}")
    
        # --- Step 3: Verify the tube is hollow (inner hole check) ---
        # A point at the center of the tube (on the axis) should be OUTSIDE the solid
        axis_point = (extrude_length / 2, 0, 0)
        is_inside_axis = result.val().isInside(axis_point)
        print(f"[Step 3 - Hollow check] Point on axis {axis_point} is inside solid: {is_inside_axis} (expected: False — hollow)")
        print(f"[Step 3 - Hollow check] {'PASS' if not is_inside_axis else 'MISMATCH: tube should be hollow'}")
    
        # A point in the wall of the tube should be INSIDE the solid
        wall_point = (extrude_length / 2, (outer_radius + inner_radius) / 2, 0)
        is_inside_wall = result.val().isInside(wall_point)
        print(f"[Step 3 - Wall check] Point in wall {wall_point} is inside solid: {is_inside_wall} (expected: True)")
        print(f"[Step 3 - Wall check] {'PASS' if is_inside_wall else 'MISMATCH: wall point should be inside solid'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - extrude_length) < TOL, \
            f"X length: expected {extrude_length}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - 2 * outer_radius) < TOL, \
            f"Y length: expected {2*outer_radius}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - 2 * outer_radius) < TOL, \
            f"Z length: expected {2*outer_radius}, got {bb.zlen:.4f}"
    
        # Volume
        vol = result.val().Volume()
        expected_vol = math.pi * (outer_radius**2 - inner_radius**2) * extrude_length
        assert abs(vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.2f}, got {vol:.2f}"
    
        # Face counts
        assert result.faces().size() == 4, \
            f"Total faces: expected 4, got {result.faces().size()}"
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() == 2, \
            f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
    
        # Hollow check — axis point should be outside
        assert not result.val().isInside(axis_point), \
            f"Axis point {axis_point} should be outside (hollow tube), but isInside returned True"
    
        # Wall check — wall point should be inside
        assert result.val().isInside(wall_point), \
            f"Wall point {wall_point} should be inside solid, but isInside returned False"
    
        # Symmetry: bounding box center Y and Z should be ~0
        center = result.val().CenterOfBoundBox()
        assert abs(center.y) < TOL, \
            f"BBox center Y: expected ~0, got {center.y:.4f}"
        assert abs(center.z) < TOL, \
            f"BBox center Z: expected ~0, got {center.z:.4f}"
    
        print("\n[Final Verification] All assertions passed ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00680715/gpt_generated.stl')
