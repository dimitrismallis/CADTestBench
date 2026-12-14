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
        rect_length = 60.0   # long side of rectangle (X direction)
        rect_width  = 20.0   # short side of rectangle (Y direction)
        trap_height = 15.0   # how far the trapezium extends beyond the rectangle (X direction)
        trap_top    = 10.0   # length of the top (shorter parallel side) of the trapezium
        extrude_depth = 10.0 # extrusion depth (Z direction)
    
        # The trapezium is isosceles with:
        #   base = rect_width = 20mm (attached to right short edge of rectangle)
        #   top  = trap_top   = 10mm (centered on the base)
        #   height = trap_height = 15mm (extending in +X direction)
        #
        # Combined profile vertices (CCW in XY plane):
        #   (0, 0)                          -- bottom-left of rectangle
        #   (rect_length, 0)                -- bottom-right of rectangle = bottom-left of trapezium base
        #   (rect_length + trap_height, (rect_width - trap_top)/2)   -- bottom-right of trapezium top
        #   (rect_length + trap_height, (rect_width + trap_top)/2)   -- top-right of trapezium top
        #   (rect_length, rect_width)       -- top-right of rectangle = top-left of trapezium base
        #   (0, rect_width)                 -- top-left of rectangle
    
        trap_offset = (rect_width - trap_top) / 2.0  # = 5.0
    
        pts = [
            (0,                          0),
            (rect_length,                0),
            (rect_length + trap_height,  trap_offset),
            (rect_length + trap_height,  rect_width - trap_offset),
            (rect_length,                rect_width),
            (0,                          rect_width),
        ]
    
        print(f"[Params] rect_length={rect_length}, rect_width={rect_width}")
        print(f"[Params] trap_height={trap_height}, trap_top={trap_top}, trap_offset={trap_offset}")
        print(f"[Params] extrude_depth={extrude_depth}")
        print(f"[Profile] Vertices: {pts}")
    
        # --- Step 1: Build the 2D profile as a closed wire using lineTo ---
        profile = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .lineTo(pts[4][0], pts[4][1])
            .lineTo(pts[5][0], pts[5][1])
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = profile.val()
        print(f"[Step 1 - Profile Wire] Type: {type(wire)}")
        bb_wire = wire.BoundingBox()
        print(f"[Step 1 - Profile Wire] BoundingBox: x=[{bb_wire.xmin:.2f}, {bb_wire.xmax:.2f}] xlen={bb_wire.xlen:.2f}")
        print(f"[Step 1 - Profile Wire] BoundingBox: y=[{bb_wire.ymin:.2f}, {bb_wire.ymax:.2f}] ylen={bb_wire.ylen:.2f}")
        expected_xlen = rect_length + trap_height  # 75
        expected_ylen = rect_width                 # 20
        print(f"[Step 1 - Profile Wire] Expected xlen={expected_xlen}, ylen={expected_ylen}")
        print(f"[Step 1 - Profile Wire] {'PASS' if abs(bb_wire.xlen - expected_xlen) < 0.01 and abs(bb_wire.ylen - expected_ylen) < 0.01 else 'MISMATCH: wire dimensions wrong'}")
    
        # --- Step 2: Extrude the profile ---
        result = profile.extrude(extrude_depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x=[{bb.xmin:.2f}, {bb.xmax:.2f}] xlen={bb.xlen:.2f}")
        print(f"[Step 2 - Extrude] BoundingBox: y=[{bb.ymin:.2f}, {bb.ymax:.2f}] ylen={bb.ylen:.2f}")
        print(f"[Step 2 - Extrude] BoundingBox: z=[{bb.zmin:.2f}, {bb.zmax:.2f}] zlen={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected xlen={rect_length + trap_height:.2f}, ylen={rect_width:.2f}, zlen={extrude_depth:.2f}")
    
        vol = result.val().Volume()
        # Volume = (area of profile) * extrude_depth
        # Profile area = rectangle area + trapezium area
        rect_area = rect_length * rect_width
        trap_area = 0.5 * (rect_width + trap_top) * trap_height
        profile_area = rect_area + trap_area
        expected_vol = profile_area * extrude_depth
        print(f"[Step 2 - Extrude] Volume: {vol:.4f}")
        print(f"[Step 2 - Extrude] Expected volume: {expected_vol:.4f} (rect_area={rect_area}, trap_area={trap_area})")
        print(f"[Step 2 - Extrude] {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH: volume wrong'}")
    
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count}")
        # Expected faces: 2 end caps + 6 side faces (one per edge of the hexagonal profile) = 8
        print(f"[Step 2 - Extrude] Expected face count: 8 (2 caps + 6 sides)")
        print(f"[Step 2 - Extrude] {'PASS' if face_count == 8 else 'MISMATCH: face count wrong'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - (rect_length + trap_height)) < TOL, \
            f"X extent: expected {rect_length + trap_height}, got {bb.xlen}"
        assert abs(bb.ylen - rect_width) < TOL, \
            f"Y extent: expected {rect_width}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_depth) < TOL, \
            f"Z extent: expected {extrude_depth}, got {bb.zlen}"
    
        # Volume check
        vol = result.val().Volume()
        assert abs(vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.2f}, got {vol:.2f}"
    
        # Face count check
        assert result.faces().size() == 8, \
            f"Face count: expected 8, got {result.faces().size()}"
    
        # Planar faces only (no cylinders in this shape)
        assert result.faces("%Plane").size() == 8, \
            f"Planar face count: expected 8, got {result.faces('%Plane').size()}"
    
        # Check the trapezium tip is at x = rect_length + trap_height
        assert abs(bb.xmax - (rect_length + trap_height)) < TOL, \
            f"xmax: expected {rect_length + trap_height}, got {bb.xmax}"
    
        # Check the rectangle starts at x=0
        assert abs(bb.xmin - 0) < TOL, \
            f"xmin: expected 0, got {bb.xmin}"
    
        # Check symmetry in Y: profile is symmetric about y = rect_width/2
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Final] Center of mass: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
        assert abs(com.y - rect_width / 2.0) < TOL, \
            f"Y center of mass: expected {rect_width/2.0}, got {com.y:.4f}"
    
        # Z center of mass should be at extrude_depth/2
        assert abs(com.z - extrude_depth / 2.0) < TOL, \
            f"Z center of mass: expected {extrude_depth/2.0}, got {com.z:.4f}"
    
        print("[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00670457/gpt_generated.stl')
