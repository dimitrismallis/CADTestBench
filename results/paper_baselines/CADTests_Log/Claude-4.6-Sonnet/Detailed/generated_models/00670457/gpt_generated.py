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
        rect_length = 0.120604   # long dimension (X)
        rect_width  = 0.051687   # short dimension (Y) = trapezium base
        extrude_h   = 0.75
    
        # Isosceles trapezium (triangle) dimensions
        # Base = rect_width = 0.051687
        # For isosceles triangle with equal sides = base:
        base = rect_width
        leg  = base  # equal sides
        tri_height = math.sqrt(leg**2 - (base/2)**2)
        print(f"[Params] rect_length={rect_length}, rect_width={rect_width}, extrude_h={extrude_h}")
        print(f"[Params] tri_height={tri_height:.6f}")
    
        # --- Step 1: Build the 2D combined profile ---
        # Profile in XY plane:
        # Rectangle: x in [0, rect_length], y in [-rect_width/2, +rect_width/2]
        # Triangle: base at x=rect_length, apex at x=rect_length + tri_height
        #
        # Vertices (going CCW):
        # A = (0,            -rect_width/2)
        # B = (rect_length,  -rect_width/2)
        # C = (rect_length + tri_height, 0)   <- apex
        # D = (rect_length,  +rect_width/2)
        # E = (0,            +rect_width/2)
        # back to A
    
        hw = rect_width / 2  # half-width
    
        profile = (
            cq.Workplane("XY")
            .moveTo(0, -hw)
            .lineTo(rect_length, -hw)
            .lineTo(rect_length + tri_height, 0)
            .lineTo(rect_length, hw)
            .lineTo(0, hw)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = profile.vals()[0]
        bb_wire = wire.BoundingBox()
        print(f"[Step 1 - Profile wire] BoundingBox: x=[{bb_wire.xmin:.6f}, {bb_wire.xmax:.6f}], y=[{bb_wire.ymin:.6f}, {bb_wire.ymax:.6f}]")
        expected_xlen = rect_length + tri_height
        expected_ylen = rect_width
        print(f"[Step 1 - Profile wire] xlen={bb_wire.xlen:.6f} (expected ~{expected_xlen:.6f})")
        print(f"[Step 1 - Profile wire] ylen={bb_wire.ylen:.6f} (expected ~{expected_ylen:.6f})")
        print(f"[Step 1 - Profile wire] {'PASS' if abs(bb_wire.xlen - expected_xlen) < 0.001 and abs(bb_wire.ylen - expected_ylen) < 0.001 else 'MISMATCH: wire dimensions wrong'}")
    
        # --- Step 2: Extrude the profile ---
        result = profile.extrude(extrude_h)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Extrude] Expected: x~{expected_xlen:.6f}, y~{expected_ylen:.6f}, z~{extrude_h:.6f}")
        vol = result.val().Volume()
        # Volume = area of profile * height
        # Area = rect area + triangle area
        rect_area = rect_length * rect_width
        tri_area  = 0.5 * base * tri_height
        profile_area = rect_area + tri_area
        expected_vol = profile_area * extrude_h
        print(f"[Step 2 - Extrude] Volume={vol:.6f} (expected ~{expected_vol:.6f})")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()}")
        print(f"[Step 2 - Extrude] {'PASS' if abs(bb.zlen - extrude_h) < 0.001 else 'MISMATCH: z height wrong'}")
        print(f"[Step 2 - Extrude] {'PASS' if abs(vol - expected_vol) / expected_vol < 0.02 else 'MISMATCH: volume wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        bb = result.val().BoundingBox()
        # X extent: rect_length + tri_height
        assert abs(bb.xlen - (rect_length + tri_height)) < TOL, \
            f"X extent: expected {rect_length + tri_height:.6f}, got {bb.xlen:.6f}"
    
        # Y extent: rect_width
        assert abs(bb.ylen - rect_width) < TOL, \
            f"Y extent: expected {rect_width:.6f}, got {bb.ylen:.6f}"
    
        # Z extent: extrude_h
        assert abs(bb.zlen - extrude_h) < TOL, \
            f"Z extent: expected {extrude_h:.6f}, got {bb.zlen:.6f}"
    
        # Volume check
        vol = result.val().Volume()
        assert abs(vol - expected_vol) / expected_vol < 0.02, \
            f"Volume: expected ~{expected_vol:.6f}, got {vol:.6f}"
    
        # Face count: pentagon prism has 7 faces (2 pentagonal + 5 lateral)
        face_count = result.faces().size()
        assert face_count == 7, \
            f"Face count: expected 7 (pentagon prism), got {face_count}"
    
        # The profile has 5 edges → 5 lateral faces + 2 end caps = 7 total
        # Check planar faces = 7 (all faces of a prism with flat profile are planar)
        planar_count = result.faces("%Plane").size()
        assert planar_count == 7, \
            f"Planar face count: expected 7, got {planar_count}"
    
        # No cylindrical faces
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count == 0, \
            f"Cylindrical face count: expected 0, got {cyl_count}"
    
        print("\n[Final verification] ALL ASSERTIONS PASSED")
        print(f"  BBox: {bb.xlen:.6f} x {bb.ylen:.6f} x {bb.zlen:.6f}")
        print(f"  Volume: {vol:.6f}")
        print(f"  Faces: {face_count}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00670457/gpt_generated.stl')
