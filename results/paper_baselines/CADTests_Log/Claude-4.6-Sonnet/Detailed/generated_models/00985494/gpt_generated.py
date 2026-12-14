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
        base_len   = 0.495408   # bottom edge length
        top_len    = 0.148743   # top edge length
        trap_h     = 0.233091   # trapezoid height (in Y direction)
        extrude_w  = 0.744939   # extrusion depth (Z direction)
    
        # --- Step 1: Define trapezoid vertices (centered bounding box, in XY plane) ---
        # Symmetric trapezoid centered at origin (bounding box centered):
        # Bottom edge: y = -trap_h/2, from x = -base_len/2 to x = +base_len/2
        # Top edge:    y = +trap_h/2, from x = -top_len/2  to x = +top_len/2
        half_base = base_len / 2.0
        half_top  = top_len  / 2.0
        half_h    = trap_h   / 2.0
    
        # Vertices in CCW order: BL -> BR -> TR -> TL
        v_bl = (-half_base, -half_h)
        v_br = ( half_base, -half_h)
        v_tr = ( half_top,   half_h)
        v_tl = (-half_top,   half_h)
    
        print(f"[Step 1 - Vertices] BL={v_bl}, BR={v_br}, TR={v_tr}, TL={v_tl}")
        print(f"[Step 1 - Vertices] Base width check: {v_br[0]-v_bl[0]:.6f} (expected {base_len:.6f})")
        print(f"[Step 1 - Vertices] Top width check:  {v_tr[0]-v_tl[0]:.6f} (expected {top_len:.6f})")
        print(f"[Step 1 - Vertices] Height check:     {v_tr[1]-v_bl[1]:.6f} (expected {trap_h:.6f})")
    
        # Compute expected centroid Y of the trapezoid (measured from bottom edge):
        # Formula: y_c = h/3 * (2*a + b) / (a + b)  where a=top, b=base
        y_centroid_from_bottom = (trap_h / 3.0) * (2.0 * top_len + base_len) / (top_len + base_len)
        # Since bottom edge is at y = -half_h, centroid in our coordinate system:
        expected_com_y = y_centroid_from_bottom - half_h
        expected_com_x = 0.0  # symmetric trapezoid
        expected_com_z = extrude_w / 2.0  # extrusion from z=0 to z=extrude_w
    
        print(f"[Step 1 - Centroid] y_centroid_from_bottom = {y_centroid_from_bottom:.6f}")
        print(f"[Step 1 - Centroid] expected_com_y (in centered coords) = {expected_com_y:.6f}")
    
        # --- Step 2: Build the 2D trapezoid wire and extrude ---
        result = (
            cq.Workplane("XY")
            .moveTo(v_bl[0], v_bl[1])
            .lineTo(v_br[0], v_br[1])
            .lineTo(v_tr[0], v_tr[1])
            .lineTo(v_tl[0], v_tl[1])
            .close()
            .extrude(extrude_w)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        edge_count = result.edges().size()
        vert_count = result.vertices().size()
    
        print(f"\n[Step 2 - Extrude] BoundingBox:")
        print(f"  xlen={bb.xlen:.6f} (expected {base_len:.6f})")
        print(f"  ylen={bb.ylen:.6f} (expected {trap_h:.6f})")
        print(f"  zlen={bb.zlen:.6f} (expected {extrude_w:.6f})")
        print(f"  xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}")
        print(f"  ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}")
        print(f"  zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}")
    
        # Trapezoid area = 0.5 * (base + top) * height
        trap_area = 0.5 * (base_len + top_len) * trap_h
        expected_vol = trap_area * extrude_w
        print(f"\n[Step 2 - Extrude] Volume: {vol:.6f} (expected {expected_vol:.6f})")
        print(f"[Step 2 - Extrude] Trap area: {trap_area:.6f}")
    
        print(f"\n[Step 2 - Extrude] Face count: {face_count} (expected 6 for a prism)")
        print(f"[Step 2 - Extrude] Edge count: {edge_count} (expected 12 for a prism)")
        print(f"[Step 2 - Extrude] Vertex count: {vert_count} (expected 8 for a prism)")
    
        x_ok  = abs(bb.xlen - base_len)  < 1e-4
        y_ok  = abs(bb.ylen - trap_h)    < 1e-4
        z_ok  = abs(bb.zlen - extrude_w) < 1e-4
        vol_ok = abs(vol - expected_vol) / expected_vol < 0.01
        print(f"\n[Step 2 - Extrude] X dim: {'PASS' if x_ok else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Y dim: {'PASS' if y_ok else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Z dim: {'PASS' if z_ok else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Volume: {'PASS' if vol_ok else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Faces: {'PASS' if face_count == 6 else 'MISMATCH'}")
    
        # --- Step 3: Verify center of mass ---
        com = cq.Shape.centerOfMass(result.val())
        print(f"\n[Step 3 - CoM] Center of mass: ({com.x:.6f}, {com.y:.6f}, {com.z:.6f})")
        print(f"[Step 3 - CoM] Expected:        ({expected_com_x:.6f}, {expected_com_y:.6f}, {expected_com_z:.6f})")
        print(f"[Step 3 - CoM] X: {'PASS' if abs(com.x - expected_com_x) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 3 - CoM] Y: {'PASS' if abs(com.y - expected_com_y) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 3 - CoM] Z: {'PASS' if abs(com.z - expected_com_z) < 1e-4 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-4
        bb = result.val().BoundingBox()
    
        # Bounding box dimension checks
        assert abs(bb.xlen - base_len) < TOL, \
            f"X (base) length: expected {base_len:.6f}, got {bb.xlen:.6f}"
        assert abs(bb.ylen - trap_h) < TOL, \
            f"Y (trap height) length: expected {trap_h:.6f}, got {bb.ylen:.6f}"
        assert abs(bb.zlen - extrude_w) < TOL, \
            f"Z (extrusion) length: expected {extrude_w:.6f}, got {bb.zlen:.6f}"
    
        # Centering checks (bounding box centered at x=0, y=0)
        assert abs(bb.xmin + half_base) < TOL, \
            f"X min: expected {-half_base:.6f}, got {bb.xmin:.6f}"
        assert abs(bb.xmax - half_base) < TOL, \
            f"X max: expected {+half_base:.6f}, got {bb.xmax:.6f}"
        assert abs(bb.ymin + half_h) < TOL, \
            f"Y min: expected {-half_h:.6f}, got {bb.ymin:.6f}"
        assert abs(bb.ymax - half_h) < TOL, \
            f"Y max: expected {+half_h:.6f}, got {bb.ymax:.6f}"
    
        # Z starts at 0, ends at extrude_w
        assert abs(bb.zmin) < TOL, \
            f"Z min: expected 0, got {bb.zmin:.6f}"
        assert abs(bb.zmax - extrude_w) < TOL, \
            f"Z max: expected {extrude_w:.6f}, got {bb.zmax:.6f}"
    
        # Volume check
        trap_area = 0.5 * (base_len + top_len) * trap_h
        expected_vol = trap_area * extrude_w
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Topology checks
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, \
            f"Edge count: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, \
            f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # All faces should be planar (trapezoid prism has no curved faces)
        assert result.faces("%Plane").size() == 6, \
            f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
    
        # Center of mass checks
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x - expected_com_x) < TOL, \
            f"CoM X: expected {expected_com_x:.6f}, got {com.x:.6f}"
        assert abs(com.y - expected_com_y) < TOL, \
            f"CoM Y: expected {expected_com_y:.6f}, got {com.y:.6f}"
        assert abs(com.z - expected_com_z) < TOL, \
            f"CoM Z: expected {expected_com_z:.6f}, got {com.z:.6f}"
    
        # X symmetry: left and right faces should be symmetric about x=0
        assert result.faces(">X").size() >= 1, "No face found at max X"
        assert result.faces("<X").size() >= 1, "No face found at min X"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00985494/gpt_generated.stl')
