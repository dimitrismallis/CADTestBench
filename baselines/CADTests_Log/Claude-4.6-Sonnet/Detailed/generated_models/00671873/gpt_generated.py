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
        base_length = 0.75
        base_height = 0.284211
        top_length  = 0.347368
        top_height  = 0.135789
        width       = 0.658737   # extrusion depth
    
        total_height = base_height + top_height  # 0.42
    
        # --- Step 1: Draw the 2D side profile in the XZ plane ---
        # Profile is an L/stair shape:
        #   (0,0) -> (0.75,0) -> (0.75, 0.284211) -> (0.347368, 0.284211)
        #   -> (0.347368, 0.42) -> (0,0.42) -> (0,0)
        # We use the XZ workplane so X is horizontal, Z is vertical, extrude along Y
    
        profile = (
            cq.Workplane("XZ")
            .moveTo(0, 0)
            .lineTo(base_length, 0)
            .lineTo(base_length, base_height)
            .lineTo(top_length, base_height)
            .lineTo(top_length, total_height)
            .lineTo(0, total_height)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire_bb = profile.val().BoundingBox()
        print(f"[Step 1 - Profile Wire] BoundingBox: x={wire_bb.xlen:.6f}, y={wire_bb.ylen:.6f}, z={wire_bb.zlen:.6f}")
        print(f"[Step 1 - Profile Wire] Expected x={base_length:.6f}, z={total_height:.6f}")
        print(f"[Step 1 - Profile Wire] {'PASS' if abs(wire_bb.xlen - base_length) < 0.001 and abs(wire_bb.zlen - total_height) < 0.001 else 'MISMATCH: profile dimensions wrong'}")
    
        # --- Step 2: Extrude the profile along Y by width (0.658737) ---
        result = profile.extrude(width)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extruded Solid] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Extruded Solid] Expected: x={base_length:.6f}, y={width:.6f}, z={total_height:.6f}")
        x_ok = abs(bb.xlen - base_length) < 0.001
        y_ok = abs(bb.ylen - width) < 0.001
        z_ok = abs(bb.zlen - total_height) < 0.001
        print(f"[Step 2 - Extruded Solid] x: {'PASS' if x_ok else 'MISMATCH'}, y: {'PASS' if y_ok else 'MISMATCH'}, z: {'PASS' if z_ok else 'MISMATCH'}")
    
        # Volume check: L-shape area * width
        # Area = base_length * base_height + top_length * top_height
        profile_area = base_length * base_height + top_length * top_height
        expected_vol = profile_area * width
        actual_vol = result.val().Volume()
        print(f"[Step 2 - Volume] Expected: {expected_vol:.6f}, Actual: {actual_vol:.6f}")
        print(f"[Step 2 - Volume] {'PASS' if abs(actual_vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH: volume wrong'}")
    
        # Face count: L-shape extrusion has 8 faces:
        #   2 L-shaped end caps + 6 rectangular side faces
        face_count = result.faces().size()
        print(f"[Step 2 - Faces] Count: {face_count} (expected 8 for L-shape extrusion)")
        print(f"[Step 2 - Faces] {'PASS' if face_count == 8 else 'MISMATCH: face count wrong'}")
    
        # Planar faces check (all faces of an L-extrusion are planar)
        planar_count = result.faces("%Plane").size()
        print(f"[Step 2 - Planar Faces] Count: {planar_count} (expected 8, all planar)")
        print(f"[Step 2 - Planar Faces] {'PASS' if planar_count == 8 else 'MISMATCH'}")
    
        # Step ledge face at z = base_height
        mid_z_faces = [f for f in result.faces().vals()
                       if abs(f.Center().z - base_height) < 0.001]
        print(f"[Step 2 - Step Ledge] Faces at z={base_height:.6f}: {len(mid_z_faces)} (expected 1)")
        print(f"[Step 2 - Step Ledge] {'PASS' if len(mid_z_faces) >= 1 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - base_length) < TOL, \
            f"X (length): expected {base_length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, \
            f"Y (width/extrusion): expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - total_height) < TOL, \
            f"Z (total height): expected {total_height:.6f}, got {bb.zlen:.6f}"
    
        # Volume: L-shape profile area * extrusion depth
        profile_area = base_length * base_height + top_length * top_height
        expected_vol = profile_area * width
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Face count: 8 faces for an L-shaped extrusion
        # (2 L-shaped end caps + 6 rectangular side faces)
        face_count = result.faces().size()
        assert face_count == 8, \
            f"Face count: expected 8, got {face_count}"
    
        # All faces should be planar (no curved surfaces)
        planar_count = result.faces("%Plane").size()
        assert planar_count == 8, \
            f"Planar face count: expected 8, got {planar_count}"
    
        # The top face should be at z = total_height
        top_face_z = result.faces(">Z").val().BoundingBox().zmax
        assert abs(top_face_z - total_height) < TOL, \
            f"Top face Z: expected {total_height:.6f}, got {top_face_z:.6f}"
    
        # The bottom face should be at z = 0
        bot_face_z = result.faces("<Z").val().BoundingBox().zmin
        assert abs(bot_face_z - 0.0) < TOL, \
            f"Bottom face Z: expected 0.0, got {bot_face_z:.6f}"
    
        # The step ledge face should exist at z = base_height
        mid_z_faces = [f for f in result.faces().vals()
                       if abs(f.Center().z - base_height) < TOL]
        assert len(mid_z_faces) >= 1, \
            f"Expected at least 1 face at z={base_height} (step ledge), found {len(mid_z_faces)}"
    
        # Bounding box min should be at origin
        assert abs(bb.xmin - 0.0) < TOL, \
            f"X min: expected 0.0, got {bb.xmin:.6f}"
        assert abs(bb.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb.zmin:.6f}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00671873/gpt_generated.stl')
