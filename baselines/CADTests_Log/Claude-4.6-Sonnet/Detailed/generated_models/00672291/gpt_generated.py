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
        length   = 0.75   # extrusion depth (Y direction)
        width    = 0.015  # main body width (thickness of vertical leg, X direction)
        height   = 0.3    # main body height (Z direction)
        ext_w    = 0.15   # top extension width (X direction)
        ext_h    = width  # top extension height = main body width = 0.015
    
        # --- Step 1: Draw the L-shaped 2D profile in the XZ plane ---
        # The L-shape consists of:
        #   - Vertical leg: x=[0, width], z=[0, height]  → 0.015 wide, 0.3 tall
        #   - Top horizontal extension: x=[0, ext_w], z=[height-ext_h, height] → 0.15 wide, 0.015 tall
        #
        # We'll draw the outline as a closed wire using lineTo/close on the XZ plane.
        # Points (x, z) going clockwise from bottom-left:
        #   (0, 0) → (width, 0) → (width, height-ext_h) → (ext_w, height-ext_h)
        #   → (ext_w, height) → (0, height) → close
    
        profile = (
            cq.Workplane("XZ")
            .moveTo(0, 0)
            .lineTo(width, 0)
            .lineTo(width, height - ext_h)
            .lineTo(ext_w, height - ext_h)
            .lineTo(ext_w, height)
            .lineTo(0, height)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = profile.vals()[0]
        bb_wire = wire.BoundingBox()
        print(f"[Step 1 - L Profile Wire] BoundingBox: x={bb_wire.xlen:.4f}, y={bb_wire.ylen:.4f}, z={bb_wire.zlen:.4f}")
        print(f"[Step 1 - L Profile Wire] Expected x={ext_w:.4f}, y=0.0000, z={height:.4f}")
        print(f"[Step 1 - L Profile Wire] xlen PASS={abs(bb_wire.xlen - ext_w) < 1e-4}, zlen PASS={abs(bb_wire.zlen - height) < 1e-4}")
    
        # --- Step 2: Extrude the L-profile along Y axis by 'length' (0.75) ---
        result = profile.extrude(length)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 2 - Extruded L] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Extruded L] Expected: x={ext_w:.4f}, y={length:.4f}, z={height:.4f}")
        print(f"[Step 2 - Extruded L] x PASS={abs(bb.xlen - ext_w) < 1e-4}")
        print(f"[Step 2 - Extruded L] y PASS={abs(bb.ylen - length) < 1e-4}")
        print(f"[Step 2 - Extruded L] z PASS={abs(bb.zlen - height) < 1e-4}")
    
        # Volume of L-shape = (vertical leg area + top extension area) * length
        # Vertical leg: width * height = 0.015 * 0.3 = 0.0045
        # Top extension: (ext_w - width) * ext_h = (0.15 - 0.015) * 0.015 = 0.135 * 0.015 = 0.002025
        # Total cross-section area = 0.0045 + 0.002025 = 0.006525
        # Volume = 0.006525 * 0.75 = 0.00489375
        vert_area = width * height
        ext_area  = (ext_w - width) * ext_h
        total_area = vert_area + ext_area
        expected_vol = total_area * length
        actual_vol = result.val().Volume()
        print(f"\n[Step 2 - Volume] Actual={actual_vol:.8f}, Expected={expected_vol:.8f}")
        print(f"[Step 2 - Volume] PASS={abs(actual_vol - expected_vol) / expected_vol < 0.01}")
    
        face_count = result.faces().size()
        print(f"[Step 2 - Faces] Count={face_count} (expected 8 for L-extrusion)")
        print(f"[Step 2 - Faces] PASS={face_count == 8}")
    
        # --- Final object verification ---
        TOL = 1e-4
        bb = result.val().BoundingBox()
    
        assert abs(bb.xlen - ext_w)  < TOL, f"X extent: expected {ext_w}, got {bb.xlen}"
        assert abs(bb.ylen - length) < TOL, f"Y extent: expected {length}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z extent: expected {height}, got {bb.zlen}"
    
        # Volume check
        vert_area  = width * height
        ext_area   = (ext_w - width) * ext_h
        total_area = vert_area + ext_area
        expected_vol = total_area * length
        actual_vol   = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.8f}, got {actual_vol:.8f}"
    
        # Face count: L-extrusion has 8 faces
        # (2 end caps + 6 side faces from the 6-segment L outline)
        assert result.faces().size() == 8, \
            f"Face count: expected 8, got {result.faces().size()}"
    
        # Check planar faces only (all faces of an extruded polygon are planar)
        assert result.faces("%Plane").size() == 8, \
            f"Planar face count: expected 8, got {result.faces('%Plane').size()}"
    
        # Check no cylindrical faces
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Bounding box min should be at origin (0,0,0) since we started at moveTo(0,0)
        # The extrusion goes in -Y direction from XZ plane by default in CadQuery
        # so ymin might be -0.75 or 0 depending on direction
        print(f"\n[Final] BBox mins: xmin={bb.xmin:.4f}, ymin={bb.ymin:.4f}, zmin={bb.zmin:.4f}")
        print(f"[Final] BBox maxs: xmax={bb.xmax:.4f}, ymax={bb.ymax:.4f}, zmax={bb.zmax:.4f}")
    
        # Verify the top extension is at the correct Z height
        top_faces = result.faces(">Z")
        top_bb = top_faces.val().BoundingBox()
        print(f"[Final] Top face Z: {top_bb.zmax:.4f} (expected {height:.4f})")
        assert abs(top_bb.zmax - height) < TOL, \
            f"Top face Z: expected {height}, got {top_bb.zmax}"
    
        # Verify the bottom face is at Z=0
        bot_faces = result.faces("<Z")
        bot_bb = bot_faces.val().BoundingBox()
        print(f"[Final] Bottom face Z: {bot_bb.zmin:.4f} (expected 0.0)")
        assert abs(bot_bb.zmin - 0.0) < TOL, \
            f"Bottom face Z: expected 0.0, got {bot_bb.zmin}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00672291/gpt_generated.stl')
