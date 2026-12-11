import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _bb_str(bb) -> str:
        return (f"xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f} | "
                f"xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}, "
                f"ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}, "
                f"zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}")
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        height = 0.00656
        od = 1.5
        wall = 0.203459
        id_d = od - 2 * wall
    
        ro = od / 2
        ri = id_d / 2
    
        # --- Step 1: Create ring as annulus extruded in +Z (on XY plane) ---
        ring_z = (
            cq.Workplane("XY")
            .circle(ro)
            .circle(ri)
            .extrude(height)
        )
    
        # --- Debug: Step 1 ---
        s1 = ring_z.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * height * (ro**2 - ri**2)
        print("[Step 1 - Ring extruded in +Z]")
        print(f"[Step 1 - Ring extruded in +Z] Params: height={height}, od={od}, id={id_d}, ro={ro}, ri={ri}")
        print(f"[Step 1 - Ring extruded in +Z] BoundingBox: {_bb_str(bb1)}")
        print(f"[Step 1 - Ring extruded in +Z] Expected BB lens (approx): x={od}, y={od}, z={height}")
        print(f"[Step 1 - Ring extruded in +Z] Volume: {s1.Volume():.9f}, expected: {expected_vol1:.9f}")
        print(f"[Step 1 - Ring extruded in +Z] Faces total: {ring_z.faces().size()} (expected: 4 for a simple ring)")
        print(f"[Step 1 - Ring extruded in +Z] Cylindrical faces: {ring_z.faces('%Cylinder').size()} (expected: 2 inner+outer)")
        print(f"[Step 1 - Ring extruded in +Z] PASS/MISMATCH: "
              f"{'PASS' if (abs(bb1.xlen-od) < 1e-4 and abs(bb1.ylen-od) < 1e-4 and abs(bb1.zlen-height) < 1e-5) else 'MISMATCH'}")
        print("")
    
        # --- Step 2: Re-orient so the ring's height is along X (extrude along x-axis) ---
        # Rotate +90° about Y: original Z axis becomes X axis.
        ring_x = ring_z.rotate((0, 0, 0), (0, 1, 0), 90)
    
        # --- Debug: Step 2 ---
        s2 = ring_x.val()
        bb2 = s2.BoundingBox()
        print("[Step 2 - Rotate so height aligns to X]")
        print(f"[Step 2 - Rotate so height aligns to X] BoundingBox: {_bb_str(bb2)}")
        print(f"[Step 2 - Rotate so height aligns to X] Expected BB lens (approx): x={height}, y={od}, z={od}")
        print(f"[Step 2 - Rotate so height aligns to X] Volume: {s2.Volume():.9f} (should match Step 1)")
        print(f"[Step 2 - Rotate so height aligns to X] Faces total: {ring_x.faces().size()}")
        print(f"[Step 2 - Rotate so height aligns to X] PASS/MISMATCH: "
              f"{'PASS' if (abs(bb2.xlen-height) < 1e-5 and abs(bb2.ylen-od) < 1e-4 and abs(bb2.zlen-od) < 1e-4) else 'MISMATCH'}")
        print("")
    
        # --- Step 3: Position so center of ring aligns with midpoint of its (X-directed) height ---
        # Ensure the mid-plane of the thickness is at X=0 by shifting by -center_x of the bounding box.
        cx = (bb2.xmin + bb2.xmax) / 2.0
        ring_x_centered = ring_x.translate((-cx, 0, 0))
    
        # --- Debug: Step 3 ---
        s3 = ring_x_centered.val()
        bb3 = s3.BoundingBox()
        cx3 = (bb3.xmin + bb3.xmax) / 2.0
        print("[Step 3 - Translate to center thickness about X=0]")
        print(f"[Step 3 - Translate to center thickness about X=0] Pre-translate center_x was: {cx:.9f}")
        print(f"[Step 3 - Translate to center thickness about X=0] BoundingBox: {_bb_str(bb3)}")
        print(f"[Step 3 - Translate to center thickness about X=0] center_x (should be ~0): {cx3:.9f}")
        print(f"[Step 3 - Translate to center thickness about X=0] PASS/MISMATCH: "
              f"{'PASS' if abs(cx3) < 1e-8 else 'MISMATCH'}")
        print("")
    
        result = ring_x_centered
    
        # --- Final object verification ---
        TOL_LEN = 1e-5
        TOL_D = 1e-4
        TOL_VOL_REL = 5e-4  # small tolerance for kernel differences
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions after rotate: thickness along X, diameters in Y and Z
        assert abs(bb.xlen - height) < TOL_LEN, f"X thickness: expected {height}, got {bb.xlen}"
        assert abs(bb.ylen - od) < TOL_D, f"Y overall diameter: expected {od}, got {bb.ylen}"
        assert abs(bb.zlen - od) < TOL_D, f"Z overall diameter: expected {od}, got {bb.zlen}"
    
        # Centered in X
        center_x = (bb.xmin + bb.xmax) / 2.0
        assert abs(center_x) < 1e-8, f"Center in X: expected ~0, got {center_x}"
    
        # Face type counts for a basic ring: 2 planar annulus faces + 2 cylindrical faces
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (inner+outer), got {cyl_faces}"
        assert plane_faces == 2, f"Planar faces: expected 2 (end faces), got {plane_faces}"
        assert result.faces().size() == 4, f"Total faces: expected 4, got {result.faces().size()}"
    
        # Volume check
        expected_vol = math.pi * height * (ro**2 - ri**2)
        vol = solid.Volume()
        rel_err = abs(vol - expected_vol) / expected_vol
        assert rel_err < TOL_VOL_REL, f"Volume: expected {expected_vol}, got {vol} (rel err {rel_err})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00680715/gpt_generated.stl')
