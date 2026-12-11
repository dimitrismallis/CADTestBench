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
        outer_radius = 20.0   # outer radius of the ring
        inner_radius = 12.0   # inner radius of the ring (hole)
        extrude_dist = 10.0   # extrusion distance along Y-axis
    
        # --- Step 1: Create the ring profile on the XZ plane ---
        # We use the XZ plane so that extrusion goes along the Y-axis.
        # Draw outer circle, then subtract inner circle to form the annulus.
        ring_profile = (
            cq.Workplane("XZ")
            .circle(outer_radius)   # outer boundary
            .circle(inner_radius)   # inner boundary (creates a hole when extruded)
        )
    
        # --- Debug: Step 1 ---
        # At this point we have pending wires (2D profile), not yet a solid
        pending = ring_profile.ctx.pendingWires
        print(f"[Step 1 - Ring Profile] Pending wires count: {len(pending)} (expected: 2)")
        print(f"[Step 1 - Ring Profile] {'PASS' if len(pending) == 2 else 'MISMATCH: expected 2 pending wires'}")
    
        # --- Step 2: Extrude the ring profile along the Y-axis ---
        # Extrude from XZ plane goes along the Y direction (may be +Y or -Y depending on normal)
        result = ring_profile.extrude(extrude_dist)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: x={2*outer_radius:.2f}, y={extrude_dist:.2f}, z={2*outer_radius:.2f}")
        print(f"[Step 2 - Extrude] xlen match: {'PASS' if abs(bb.xlen - 2*outer_radius) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] ylen match: {'PASS' if abs(bb.ylen - extrude_dist) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] zlen match: {'PASS' if abs(bb.zlen - 2*outer_radius) < 0.1 else 'MISMATCH'}")
    
        vol = result.val().Volume()
        # Volume = pi * (R_outer^2 - R_inner^2) * height
        expected_vol = math.pi * (outer_radius**2 - inner_radius**2) * extrude_dist
        print(f"[Step 2 - Extrude] Volume: {vol:.4f} (expected: {expected_vol:.4f})")
        print(f"[Step 2 - Extrude] Volume match: {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # Face count: a ring (hollow cylinder) has:
        # - 2 flat annular faces (top and bottom, each with outer + inner boundary)
        # - 1 outer cylindrical face
        # - 1 inner cylindrical face
        # Total = 4 faces
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected: 4)")
        print(f"[Step 2 - Extrude] Face count match: {'PASS' if face_count == 4 else 'MISMATCH'}")
    
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Extrude] Cylindrical faces: {cyl_faces} (expected: 2 — inner and outer)")
        print(f"[Step 2 - Extrude] Cyl face match: {'PASS' if cyl_faces == 2 else 'MISMATCH'}")
    
        plane_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Extrude] Planar faces: {plane_faces} (expected: 2 — top and bottom annuli)")
        print(f"[Step 2 - Extrude] Plane face match: {'PASS' if plane_faces == 2 else 'MISMATCH'}")
    
        # --- Debug: Center of mass ---
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 2 - Extrude] Center of mass: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
        print(f"[Step 2 - Extrude] CoM X~0: {'PASS' if abs(com.x) < 0.1 else 'MISMATCH'}")
        # CoM Y should be at +/- extrude_dist/2 (sign depends on extrusion direction)
        print(f"[Step 2 - Extrude] |CoM Y|~{extrude_dist/2}: {'PASS' if abs(abs(com.y) - extrude_dist/2) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] CoM Z~0: {'PASS' if abs(com.z) < 0.1 else 'MISMATCH'}")
    
        # --- Debug: Bounding box Y extents ---
        print(f"[Step 2 - Extrude] BBox Y range: [{bb.ymin:.4f}, {bb.ymax:.4f}]")
        print(f"[Step 2 - Extrude] Ring spans {extrude_dist}mm along Y-axis: "
              f"{'PASS' if abs(bb.ylen - extrude_dist) < 0.1 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.1
        VOL_TOL_REL = 0.01  # 1% relative tolerance
    
        bb = result.val().BoundingBox()
    
        # Bounding box checks — ring spans 2*outer_radius in X and Z, extrude_dist in Y
        assert abs(bb.xlen - 2 * outer_radius) < TOL, \
            f"X extent: expected {2*outer_radius}, got {bb.xlen}"
        assert abs(bb.ylen - extrude_dist) < TOL, \
            f"Y extent (extrusion along Y): expected {extrude_dist}, got {bb.ylen}"
        assert abs(bb.zlen - 2 * outer_radius) < TOL, \
            f"Z extent: expected {2*outer_radius}, got {bb.zlen}"
    
        # Volume check: pi * (R_outer^2 - R_inner^2) * height
        vol = result.val().Volume()
        expected_vol = math.pi * (outer_radius**2 - inner_radius**2) * extrude_dist
        assert abs(vol - expected_vol) / expected_vol < VOL_TOL_REL, \
            f"Volume: expected ~{expected_vol:.2f}, got {vol:.2f}"
    
        # Face topology checks
        assert result.faces().size() == 4, \
            f"Face count: expected 4, got {result.faces().size()}"
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() == 2, \
            f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
    
        # Center of mass symmetry:
        # X and Z should be ~0 (ring is centered on origin in XZ plane)
        # |Y| should be extrude_dist/2 (midpoint of extrusion, sign depends on direction)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, \
            f"CoM X: expected ~0, got {com.x}"
        assert abs(abs(com.y) - extrude_dist / 2) < TOL, \
            f"CoM |Y|: expected ~{extrude_dist/2}, got |{com.y}|={abs(com.y)}"
        assert abs(com.z) < TOL, \
            f"CoM Z: expected ~0, got {com.z}"
    
        # Verify the hole exists: a point at the center axis of the ring should NOT be inside the solid
        # Use the midpoint along Y for the test
        y_mid = (bb.ymin + bb.ymax) / 2.0
        center_point = (0, y_mid, 0)
        assert not result.val().isInside(center_point), \
            f"Center point {center_point} should be OUTSIDE (inside the hole), but isInside returned True"
    
        # Verify a point in the ring wall IS inside the solid
        wall_point = ((outer_radius + inner_radius) / 2, y_mid, 0)
        assert result.val().isInside(wall_point), \
            f"Wall point {wall_point} should be INSIDE the ring solid, but isInside returned False"
    
        # Verify a point outside the ring is NOT inside
        outside_point = (outer_radius + 5, y_mid, 0)
        assert not result.val().isInside(outside_point), \
            f"Outside point {outside_point} should be OUTSIDE the ring, but isInside returned True"
    
        print("\n[Final Verification] All assertions passed! ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00670279/gpt_generated.stl')
