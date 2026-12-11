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
        horiz_len = 0.024896   # horizontal section length
        vert_len  = 0.752339   # vertical section length
        thickness = 0.018672   # extrusion depth (into Z)
    
        # Width of the L-shape arms (we'll use horiz_len as the arm width too)
        arm_width = horiz_len  # ~0.024896 units wide arms
    
        # --- Step 1: Define profile points ---
        # L-shape profile in XY plane:
        # Vertical arm: from y=0 to y=vert_len, width=arm_width (along X)
        # Horizontal arm: extends from x=0 to x=horiz_len*2 at the bottom, height=arm_width
        # The right side of the vertical arm has a slight spline curve
    
        p0 = (0.0, 0.0)                          # bottom-left
        p1 = (horiz_len * 2, 0.0)                # bottom-right of horizontal arm
        p2 = (horiz_len * 2, arm_width)          # top-right of horizontal arm
        p3 = (arm_width, arm_width)              # inner corner of L
        p4 = (arm_width, vert_len)               # top-right of vertical section
        p5 = (0.0, vert_len)                     # top-left
    
        # Spline control point for slight curve on right side of vertical arm
        spline_mid_x = arm_width * 1.3           # slight bulge to the right
        spline_mid_y = (arm_width + vert_len) / 2.0
        spline_ctrl = (spline_mid_x, spline_mid_y)
    
        print(f"[Step 1 - Profile Points]")
        print(f"  P0={p0}")
        print(f"  P1={p1}")
        print(f"  P2={p2}")
        print(f"  P3={p3}")
        print(f"  Spline ctrl={spline_ctrl}")
        print(f"  P4={p4}")
        print(f"  P5={p5}")
        print(f"  arm_width={arm_width:.6f}")
        print(f"  horiz_len={horiz_len:.6f}")
        print(f"  vert_len={vert_len:.6f}")
        print(f"  thickness={thickness:.6f}")
    
        # --- Step 2: Build the closed 2D profile and extrude ---
        # Path: P0 -> P1 -> P2 -> P3 -> spline(P3->ctrl->P4) -> P5 -> close (back to P0)
    
        result = (
            cq.Workplane("XY")
            .moveTo(p0[0], p0[1])
            .lineTo(p1[0], p1[1])
            .lineTo(p2[0], p2[1])
            .lineTo(p3[0], p3[1])
            .spline(
                [spline_ctrl, p4],
                includeCurrent=True
            )
            .lineTo(p5[0], p5[1])
            .close()
            .extrude(thickness)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        faces_count = result.faces().size()
        edges_count = result.edges().size()
    
        print(f"\n[Step 2 - Extruded L-shape]")
        print(f"  BoundingBox:")
        print(f"    x: [{bb.xmin:.6f}, {bb.xmax:.6f}] len={bb.xlen:.6f}")
        print(f"    y: [{bb.ymin:.6f}, {bb.ymax:.6f}] len={bb.ylen:.6f}")
        print(f"    z: [{bb.zmin:.6f}, {bb.zmax:.6f}] len={bb.zlen:.6f}")
        print(f"  Volume: {vol:.8f}")
        print(f"  Faces: {faces_count}")
        print(f"  Edges: {edges_count}")
    
        # Expected values
        exp_xlen = horiz_len * 2   # 0.049792
        exp_ylen = vert_len         # 0.752339
        exp_zlen = thickness        # 0.018672
    
        # Approximate volume: L-shape area * thickness
        # L area = vertical_arm_area + horizontal_extension_area
        # vertical_arm_area = arm_width * vert_len
        # horizontal_extension_area = (horiz_len*2 - arm_width) * arm_width
        vert_area = arm_width * vert_len
        horiz_extra_area = (horiz_len * 2 - arm_width) * arm_width
        approx_area = vert_area + horiz_extra_area
        approx_vol = approx_area * thickness
    
        print(f"\n  Expected xlen~{exp_xlen:.6f}, ylen~{exp_ylen:.6f}, zlen~{exp_zlen:.6f}")
        print(f"  Approx L-area: {approx_area:.8f}")
        print(f"  Approx volume: {approx_vol:.8f}")
        print(f"  xlen {'PASS' if abs(bb.xlen - exp_xlen) < 0.002 else 'MISMATCH: got ' + str(bb.xlen)}")
        print(f"  ylen {'PASS' if abs(bb.ylen - exp_ylen) < 0.002 else 'MISMATCH: got ' + str(bb.ylen)}")
        print(f"  zlen {'PASS' if abs(bb.zlen - exp_zlen) < 0.002 else 'MISMATCH: got ' + str(bb.zlen)}")
    
        # Check for non-planar faces (from spline)
        plane_faces = result.faces("%Plane").size()
        cyl_faces   = result.faces("%Cylinder").size()
        print(f"  Planar faces: {plane_faces}")
        print(f"  Cylindrical faces: {cyl_faces}")
    
        # --- Final object verification ---
        TOL = 0.002
    
        # Bounding box
        assert abs(bb.xlen - exp_xlen) < TOL, \
            f"X length: expected ~{exp_xlen:.6f}, got {bb.xlen:.6f}"
        assert abs(bb.ylen - exp_ylen) < TOL, \
            f"Y length: expected ~{exp_ylen:.6f}, got {bb.ylen:.6f}"
        assert abs(bb.zlen - exp_zlen) < TOL, \
            f"Z length: expected ~{exp_zlen:.6f}, got {bb.zlen:.6f}"
    
        # Volume: positive and less than bounding box volume
        bbox_vol = exp_xlen * exp_ylen * exp_zlen
        assert vol > 0, f"Volume must be positive, got {vol}"
        assert vol < bbox_vol, \
            f"Volume {vol:.8f} should be < bbox volume {bbox_vol:.8f}"
    
        # Volume should be close to approximate L-shape volume
        # Allow 20% tolerance due to spline curve
        assert abs(vol - approx_vol) / approx_vol < 0.20, \
            f"Volume {vol:.8f} deviates >20% from approx {approx_vol:.8f}"
    
        # At least 5 faces for an L-shape extrusion
        assert faces_count >= 5, \
            f"Expected >= 5 faces for L-shape, got {faces_count}"
    
        # Z extent
        assert abs(bb.zmin) < TOL, f"Z min should be ~0, got {bb.zmin:.6f}"
        assert abs(bb.zmax - thickness) < TOL, \
            f"Z max should be ~{thickness:.6f}, got {bb.zmax:.6f}"
    
        # Y extent
        assert abs(bb.ymin) < TOL, f"Y min should be ~0, got {bb.ymin:.6f}"
        assert abs(bb.ymax - vert_len) < TOL, \
            f"Y max should be ~{vert_len:.6f}, got {bb.ymax:.6f}"
    
        # X extent
        assert abs(bb.xmin) < TOL, f"X min should be ~0, got {bb.xmin:.6f}"
    
        print(f"\n[Final Verification] All assertions PASSED")
        print(f"  L-shaped object dimensions: {bb.xlen:.6f} x {bb.ylen:.6f} x {bb.zlen:.6f}")
        print(f"  Volume: {vol:.8f}")
        print(f"  Faces: {faces_count}, Edges: {edges_count}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00995733/gpt_generated.stl')
