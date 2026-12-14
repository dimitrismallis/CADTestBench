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
        rect_length = 100.0   # X direction
        rect_width  = 90.0    # Y direction (shorter side)
        extrude_h   = 3.0     # small extrusion height
    
        # Trapezium parameters
        trap_base   = (2.0/3.0) * rect_width   # ~60mm
        leg_len     = trap_base / 10.0          # ~6mm
        base_angle  = 45.0                      # degrees
        leg_dx      = leg_len * math.cos(math.radians(base_angle))  # ~4.243mm (height of trap)
        leg_dy      = leg_len * math.sin(math.radians(base_angle))  # ~4.243mm (half-width reduction per side)
        trap_top    = trap_base - 2 * leg_dy    # ~51.515mm
    
        # Trapezium center offset: marginally to the right of center of shorter edge
        # "right" here means in +Y direction (along the shorter edge)
        trap_offset_y = 3.0  # marginally to the right
    
        # Rectangle corners (centered at origin)
        rx = rect_length / 2.0   # 50
        ry = rect_width  / 2.0   # 45
    
        # Trapezium base is on the right shorter edge (x = +rx)
        # Base spans from (rx, trap_offset_y - trap_base/2) to (rx, trap_offset_y + trap_base/2)
        trap_base_y_lo = trap_offset_y - trap_base / 2.0   # 3 - 30 = -27
        trap_base_y_hi = trap_offset_y + trap_base / 2.0   # 3 + 30 = +33
    
        # Trapezium top (at x = rx + leg_dx)
        trap_top_x    = rx + leg_dx
        trap_top_y_lo = trap_offset_y - trap_top / 2.0     # 3 - 25.757 = -22.757
        trap_top_y_hi = trap_offset_y + trap_top / 2.0     # 3 + 25.757 = +28.757
    
        print(f"[Params] rect: {rect_length} x {rect_width}, extrude: {extrude_h}")
        print(f"[Params] trap_base={trap_base:.3f}, leg_len={leg_len:.3f}, leg_dx={leg_dx:.3f}, leg_dy={leg_dy:.3f}")
        print(f"[Params] trap_top={trap_top:.3f}, trap_offset_y={trap_offset_y}")
        print(f"[Params] trap_base_y: [{trap_base_y_lo:.3f}, {trap_base_y_hi:.3f}]")
        print(f"[Params] trap_top_x={trap_top_x:.3f}, trap_top_y: [{trap_top_y_lo:.3f}, {trap_top_y_hi:.3f}]")
    
        # --- Step 1: Build the combined 2D profile as a closed wire ---
        # We trace the outline of rectangle + trapezium as one closed polygon.
        # Starting from bottom-left corner of rectangle, going clockwise:
        # 1. (-rx, -ry)  bottom-left
        # 2. (+rx, -ry)  bottom-right (but we need to handle the trapezium on right edge)
        #    The right edge goes from (rx, -ry) up to (rx, trap_base_y_lo),
        #    then the trapezium juts out to the right, then back to (rx, trap_base_y_hi),
        #    then continues up to (rx, +ry)
        # 3. (+rx, +ry)  top-right
        # 4. (-rx, +ry)  top-left
        # back to start
    
        # Vertices in order (counter-clockwise when viewed from +Z):
        pts = [
            (-rx,           -ry),            # 0: bottom-left rect
            ( rx,           -ry),            # 1: bottom-right rect
            ( rx,           trap_base_y_lo), # 2: start of trap base (lower)
            ( trap_top_x,   trap_top_y_lo),  # 3: trap top-lower corner
            ( trap_top_x,   trap_top_y_hi),  # 4: trap top-upper corner
            ( rx,           trap_base_y_hi), # 5: end of trap base (upper)
            ( rx,           ry),             # 6: top-right rect
            (-rx,           ry),             # 7: top-left rect
        ]
    
        print(f"[Step 1] Profile vertices:")
        for i, p in enumerate(pts):
            print(f"  [{i}] ({p[0]:.3f}, {p[1]:.3f})")
    
        # Build the wire using lineTo
        wire = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .lineTo(pts[4][0], pts[4][1])
            .lineTo(pts[5][0], pts[5][1])
            .lineTo(pts[6][0], pts[6][1])
            .lineTo(pts[7][0], pts[7][1])
            .close()
        )
    
        # --- Debug: Step 1 ---
        bb_wire = wire.val().BoundingBox()
        print(f"[Step 1 - Wire] BoundingBox: x=[{bb_wire.xmin:.3f}, {bb_wire.xmax:.3f}] xlen={bb_wire.xlen:.3f}")
        print(f"[Step 1 - Wire] BoundingBox: y=[{bb_wire.ymin:.3f}, {bb_wire.ymax:.3f}] ylen={bb_wire.ylen:.3f}")
        expected_xlen = trap_top_x - (-rx)
        expected_ylen = ry - (-ry)
        print(f"[Step 1 - Wire] Expected xlen={expected_xlen:.3f}, ylen={expected_ylen:.3f}")
        print(f"[Step 1 - Wire] {'PASS' if abs(bb_wire.xlen - expected_xlen) < 0.1 and abs(bb_wire.ylen - expected_ylen) < 0.1 else 'MISMATCH: wire bounds wrong'}")
    
        # --- Step 2: Extrude the profile ---
        result = wire.extrude(extrude_h)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x=[{bb.xmin:.3f}, {bb.xmax:.3f}] xlen={bb.xlen:.3f}")
        print(f"[Step 2 - Extrude] BoundingBox: y=[{bb.ymin:.3f}, {bb.ymax:.3f}] ylen={bb.ylen:.3f}")
        print(f"[Step 2 - Extrude] BoundingBox: z=[{bb.zmin:.3f}, {bb.zmax:.3f}] zlen={bb.zlen:.3f}")
        print(f"[Step 2 - Extrude] Expected xlen={expected_xlen:.3f}, ylen={expected_ylen:.3f}, zlen={extrude_h:.3f}")
    
        vol = result.val().Volume()
        # Area of profile = rect area + trap area
        rect_area = rect_length * rect_width
        trap_area  = 0.5 * (trap_base + trap_top) * leg_dx
        profile_area = rect_area + trap_area
        expected_vol = profile_area * extrude_h
        print(f"[Step 2 - Extrude] Volume: {vol:.3f}, Expected: {expected_vol:.3f}")
        print(f"[Step 2 - Extrude] rect_area={rect_area:.3f}, trap_area={trap_area:.3f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()}")
        print(f"[Step 2 - Extrude] {'PASS' if abs(bb.zlen - extrude_h) < 0.01 else 'MISMATCH: z height wrong'}")
        print(f"[Step 2 - Extrude] {'PASS' if abs(vol - expected_vol) / expected_vol < 0.02 else 'MISMATCH: volume wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xmin - (-rx)) < TOL, f"xmin: expected {-rx}, got {bb.xmin}"
        assert abs(bb.xmax - trap_top_x) < TOL, f"xmax: expected {trap_top_x:.3f}, got {bb.xmax:.3f}"
        assert abs(bb.xlen - expected_xlen) < TOL, f"xlen: expected {expected_xlen:.3f}, got {bb.xlen:.3f}"
        assert abs(bb.ymin - (-ry)) < TOL, f"ymin: expected {-ry}, got {bb.ymin}"
        assert abs(bb.ymax - ry) < TOL, f"ymax: expected {ry}, got {bb.ymax}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"ylen: expected {expected_ylen:.3f}, got {bb.ylen:.3f}"
        assert abs(bb.zlen - extrude_h) < TOL, f"zlen: expected {extrude_h}, got {bb.zlen}"
    
        # Volume check
        vol = result.val().Volume()
        assert abs(vol - expected_vol) / expected_vol < 0.02, \
            f"Volume: expected ~{expected_vol:.2f}, got {vol:.2f}"
    
        # Face count: 8-sided polygon extruded = 8 side faces + 2 top/bottom = 10
        face_count = result.faces().size()
        assert face_count == 10, f"Face count: expected 10, got {face_count}"
    
        # The solid should contain the rectangle center
        solid = result.val()
        assert solid.isInside((0, 0, extrude_h / 2)), "Center of rectangle should be inside solid"
    
        # The trapezium tip should be inside the solid
        trap_tip = (trap_top_x - 0.1, trap_offset_y, extrude_h / 2)
        assert solid.isInside(trap_tip), f"Trapezium tip region should be inside solid: {trap_tip}"
    
        # A point outside the trapezium but beyond the rectangle edge should NOT be inside
        outside_pt = (rx + leg_dx + 1.0, trap_offset_y, extrude_h / 2)
        assert not solid.isInside(outside_pt), f"Point beyond trapezium should be outside: {outside_pt}"
    
        # The trapezium is offset: center of trap base is at y=trap_offset_y > 0
        assert trap_offset_y > 0, "Trapezium should be offset to the right (positive Y)"
    
        print("\n[Final Verification] All assertions PASSED.")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00670960/gpt_generated.stl')
