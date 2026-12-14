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
        outer_radius = 20.0   # mm
        inner_radius = 12.0   # mm
        height       = 10.0   # mm
    
        # --- Step 1: Create the outer circle profile ---
        outer = cq.Workplane("XY").circle(outer_radius)
    
        # --- Debug: Step 1 ---
        print(f"[Step 1 - Outer circle] Stack size: {outer.size()} (expected: 1 pending wire)")
        print(f"[Step 1 - Outer circle] {'PASS' if outer.size() == 1 else 'MISMATCH: expected 1 item on stack'}")
    
        # --- Step 2: Add inner circle to form the annulus profile ---
        # In CadQuery, chaining .circle() calls on the same workplane adds both as
        # pending wires internally (ctx.pendingWires). The visible stack size stays 1
        # (the last drawn wire), but both wires are queued for the next 3D operation.
        annulus_profile = (
            cq.Workplane("XY")
            .circle(outer_radius)   # outer boundary
            .circle(inner_radius)   # inner boundary (creates a hole when extruded)
        )
    
        # --- Debug: Step 2 ---
        # Stack size is 1 (last wire on visible stack); both wires are in pendingWires internally
        pending_count = len(annulus_profile.ctx.pendingWires)
        print(f"[Step 2 - Annulus profile] Visible stack size: {annulus_profile.size()} (expected: 1 — last wire on stack)")
        print(f"[Step 2 - Annulus profile] Internal pending wires: {pending_count} (expected: 2 — outer + inner)")
        print(f"[Step 2 - Annulus profile] Stack size: {'PASS' if annulus_profile.size() == 1 else 'MISMATCH'}")
        print(f"[Step 2 - Annulus profile] Pending wires: {'PASS' if pending_count == 2 else 'MISMATCH'}")
    
        # --- Step 3: Extrude the annulus profile to create the 3D ring ---
        result = annulus_profile.extrude(height)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * (outer_radius**2 - inner_radius**2) * height
        face_count = result.faces().size()
        cyl_face_count = result.faces("%Cylinder").size()
        plane_face_count = result.faces("%Plane").size()
    
        print(f"[Step 3 - Extruded annulus] BoundingBox:")
        print(f"  xlen={bb.xlen:.4f} (expected: {2*outer_radius:.4f})")
        print(f"  ylen={bb.ylen:.4f} (expected: {2*outer_radius:.4f})")
        print(f"  zlen={bb.zlen:.4f} (expected: {height:.4f})")
        print(f"[Step 3 - Extruded annulus] Volume: {vol:.4f} (expected: {expected_vol:.4f})")
        print(f"[Step 3 - Extruded annulus] Total faces: {face_count} (expected: 4 — top, bottom, outer cyl, inner cyl)")
        print(f"[Step 3 - Extruded annulus] Cylindrical faces: {cyl_face_count} (expected: 2 — outer and inner)")
        print(f"[Step 3 - Extruded annulus] Planar faces: {plane_face_count} (expected: 2 — top and bottom)")
    
        bb_x_ok  = abs(bb.xlen - 2*outer_radius) < 0.01
        bb_y_ok  = abs(bb.ylen - 2*outer_radius) < 0.01
        bb_z_ok  = abs(bb.zlen - height) < 0.01
        vol_ok   = abs(vol - expected_vol) / expected_vol < 0.01
        face_ok  = face_count == 4
        cyl_ok   = cyl_face_count == 2
        plane_ok = plane_face_count == 2
    
        print(f"[Step 3 - Extruded annulus] BBox X:     {'PASS' if bb_x_ok  else 'MISMATCH'}")
        print(f"[Step 3 - Extruded annulus] BBox Y:     {'PASS' if bb_y_ok  else 'MISMATCH'}")
        print(f"[Step 3 - Extruded annulus] BBox Z:     {'PASS' if bb_z_ok  else 'MISMATCH'}")
        print(f"[Step 3 - Extruded annulus] Volume:     {'PASS' if vol_ok   else 'MISMATCH'}")
        print(f"[Step 3 - Extruded annulus] Faces:      {'PASS' if face_ok  else 'MISMATCH'}")
        print(f"[Step 3 - Extruded annulus] Cyl faces:  {'PASS' if cyl_ok   else 'MISMATCH'}")
        print(f"[Step 3 - Extruded annulus] Plane faces:{'PASS' if plane_ok else 'MISMATCH'}")
    
        # --- Step 4: Verify center of mass is at (0, 0, height/2) ---
        com = cq.Shape.centerOfMass(result.val())
        com_ok = abs(com.x) < 0.01 and abs(com.y) < 0.01 and abs(com.z - height/2) < 0.01
        print(f"[Step 4 - Center of mass] CoM: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
        print(f"[Step 4 - Center of mass] Expected: (0.0000, 0.0000, {height/2:.4f})")
        print(f"[Step 4 - Center of mass] {'PASS' if com_ok else 'MISMATCH'}")
    
        # --- Step 5: Hollow and wall point checks ---
        inner_point = (0.0, 0.0, height / 2)                    # center of hollow bore
        mid_r = (outer_radius + inner_radius) / 2               # midpoint of wall
        wall_point  = (mid_r, 0.0, height / 2)                  # inside the solid wall
        is_hollow   = not result.val().isInside(inner_point)
        is_solid_wall = result.val().isInside(wall_point)
        print(f"[Step 5 - Hollow check] Center point inside solid: {result.val().isInside(inner_point)} (expected: False)")
        print(f"[Step 5 - Hollow check] Wall point inside solid:   {is_solid_wall} (expected: True)")
        print(f"[Step 5 - Hollow check] Hollow: {'PASS' if is_hollow     else 'MISMATCH'}")
        print(f"[Step 5 - Hollow check] Wall:   {'PASS' if is_solid_wall else 'MISMATCH'}")
    
        # --- Step 6: Circular edge count ---
        circ_edge_count = result.edges("%Circle").size()
        print(f"[Step 6 - Circular edges] Count: {circ_edge_count} (expected: 4 — top outer, top inner, bottom outer, bottom inner)")
        print(f"[Step 6 - Circular edges] {'PASS' if circ_edge_count == 4 else 'MISMATCH'}")
    
        # =========================================================================
        # --- Final object verification ---
        # =========================================================================
        TOL     = 0.01
        REL_TOL = 0.005   # 0.5% relative tolerance for volume
    
        bb = result.val().BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - 2*outer_radius) < TOL, \
            f"BBox X: expected {2*outer_radius:.4f}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - 2*outer_radius) < TOL, \
            f"BBox Y: expected {2*outer_radius:.4f}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - height) < TOL, \
            f"BBox Z: expected {height:.4f}, got {bb.zlen:.4f}"
    
        # Bounding box centered at (0, 0, height/2)
        assert abs((bb.xmin + bb.xmax) / 2) < TOL, \
            f"BBox center X: expected 0, got {(bb.xmin + bb.xmax)/2:.4f}"
        assert abs((bb.ymin + bb.ymax) / 2) < TOL, \
            f"BBox center Y: expected 0, got {(bb.ymin + bb.ymax)/2:.4f}"
        assert abs((bb.zmin + bb.zmax) / 2 - height/2) < TOL, \
            f"BBox center Z: expected {height/2:.4f}, got {(bb.zmin + bb.zmax)/2:.4f}"
    
        # Volume: π × (R_outer² − R_inner²) × h
        expected_vol = math.pi * (outer_radius**2 - inner_radius**2) * height
        actual_vol   = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < REL_TOL, \
            f"Volume: expected {expected_vol:.4f}, got {actual_vol:.4f}"
    
        # Face counts
        assert result.faces().size() == 4, \
            f"Total faces: expected 4, got {result.faces().size()}"
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() == 2, \
            f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
    
        # Circular edge count: 4 (top outer, top inner, bottom outer, bottom inner)
        assert result.edges("%Circle").size() == 4, \
            f"Circular edges: expected 4, got {result.edges('%Circle').size()}"
    
        # Center of mass at (0, 0, height/2)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL,               f"CoM X: expected 0, got {com.x:.4f}"
        assert abs(com.y) < TOL,               f"CoM Y: expected 0, got {com.y:.4f}"
        assert abs(com.z - height/2) < TOL,    f"CoM Z: expected {height/2:.4f}, got {com.z:.4f}"
    
        # Hollow check: bore center must be outside the solid
        assert not result.val().isInside((0.0, 0.0, height/2)), \
            "Hollow check failed: bore center should be outside the solid"
    
        # Wall check: midwall point must be inside the solid
        mid_r = (outer_radius + inner_radius) / 2
        assert result.val().isInside((mid_r, 0.0, height/2)), \
            f"Wall check failed: midwall point at r={mid_r:.2f} should be inside the solid"
    
        # Outer boundary check: point just outside outer radius must be outside the solid
        outside_point = (outer_radius + 1.0, 0.0, height/2)
        assert not result.val().isInside(outside_point), \
            f"Outer boundary check failed: point at r={outer_radius+1:.2f} should be outside the solid"
    
        # Inner boundary check: point just inside inner radius must be outside the solid (hollow)
        bore_point = (inner_radius * 0.5, 0.0, height/2)
        assert not result.val().isInside(bore_point), \
            f"Inner boundary check failed: point at r={inner_radius*0.5:.2f} should be outside (in the bore)"
    
        print("\n[Final verification] ALL ASSERTIONS PASSED ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00003801/gpt_generated.stl')
