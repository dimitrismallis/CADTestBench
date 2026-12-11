import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Units are treated as mm by CadQuery; we use the given "units" consistently.
    
        # --- Parameters ---
        L = 0.75
        W = 0.28043
        H = 0.02045
    
        cut_L = 0.318403
        cut_W = 0.157741
        cut_y_offset = 0.021963  # +Y offset from the prism's width midpoint (which is at y=0)
    
        TOL = 1e-4
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_vol1 = L * W * H
        print("[Step 1 - Base prism]")
        print(f"  BoundingBox (x,y,z) = ({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) ; expected=({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"  Volume = {vol1:.9f} ; expected={expected_vol1:.9f}")
        print(f"  Faces count = {result.faces().size()} ; expected=6")
        print(f"  PASS dims? {abs(bb1.xlen-L)<TOL and abs(bb1.ylen-W)<TOL and abs(bb1.zlen-H)<TOL}")
    
        # --- Step 2: Rectangular cut-out (through cut) ---
        # Centered in X, and offset in +Y by cut_y_offset.
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, cut_y_offset)
            .rect(cut_L, cut_W)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        cut_vol = cut_L * cut_W * H
        expected_vol2 = expected_vol1 - cut_vol
        cyl_faces2 = result.faces("%Cylinder").size()
        print("[Step 2 - Cut-out]")
        print(f"  BoundingBox (x,y,z) = ({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) ; expected unchanged=({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"  Volume = {vol2:.9f} ; expected={expected_vol2:.9f} (base - rectangular through-cut)")
        print(f"  Faces count = {result.faces().size()} (should be > 6 due to interior pocket faces)")
        print(f"  Cylindrical faces = {cyl_faces2} ; expected=0")
        print(f"  PASS volume? {abs(vol2-expected_vol2) < 5e-6}")
    
        # --- Step 3: Rotate entire part -90 degrees about X axis ---
        result = result.rotate((0, 0, 0), (1, 0, 0), -90)
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        vol3 = s3.Volume()
        # Rotation should not change volume; bbox dims permute: X stays L, Y becomes H, Z becomes W (magnitudes).
        print("[Step 3 - Rotate -90deg about X]")
        print(f"  BoundingBox (x,y,z) = ({bb3.xlen:.6f}, {bb3.ylen:.6f}, {bb3.zlen:.6f}) ; expected approx=({L:.6f}, {H:.6f}, {W:.6f})")
        print(f"  Volume = {vol3:.9f} ; expected={expected_vol2:.9f}")
        print(f"  PASS bbox permute? {abs(bb3.xlen-L)<TOL and abs(bb3.ylen-H)<TOL and abs(bb3.zlen-W)<TOL}")
    
        # --- Step 4: Translate to center in world coordinates (center of bounding box to origin) ---
        cbb3 = s3.CenterOfBoundBox()
        result = result.translate((-cbb3.x, -cbb3.y, -cbb3.z))
    
        # --- Debug: Step 4 ---
        s4 = result.val()
        bb4 = s4.BoundingBox()
        cbb4 = s4.CenterOfBoundBox()
        vol4 = s4.Volume()
        print("[Step 4 - Center to origin]")
        print(f"  CenterOfBoundBox = ({cbb4.x:.6f}, {cbb4.y:.6f}, {cbb4.z:.6f}) ; expected=(0,0,0)")
        print(f"  BoundingBox mins = ({bb4.xmin:.6f}, {bb4.ymin:.6f}, {bb4.zmin:.6f})")
        print(f"  BoundingBox maxs = ({bb4.xmax:.6f}, {bb4.ymax:.6f}, {bb4.zmax:.6f})")
        print(f"  BoundingBox lens = ({bb4.xlen:.6f}, {bb4.ylen:.6f}, {bb4.zlen:.6f}) ; expected=({L:.6f}, {H:.6f}, {W:.6f})")
        print(f"  Volume = {vol4:.9f} ; expected={expected_vol2:.9f}")
        print(f"  PASS centered? {abs(cbb4.x)<TOL and abs(cbb4.y)<TOL and abs(cbb4.z)<TOL}")
    
        # --- Final object verification ---
        final = result
        sf = final.val()
        bbf = sf.BoundingBox()
        cbbf = sf.CenterOfBoundBox()
        volf = sf.Volume()
    
        # Overall dimensions after rotation: X=L, Y=H, Z=W
        assert abs(bbf.xlen - L) < TOL, f"X length: expected {L}, got {bbf.xlen}"
        assert abs(bbf.ylen - H) < TOL, f"Y length (thickness after rotation): expected {H}, got {bbf.ylen}"
        assert abs(bbf.zlen - W) < TOL, f"Z length (width after rotation): expected {W}, got {bbf.zlen}"
    
        # Centered placement
        assert abs(cbbf.x) < TOL and abs(cbbf.y) < TOL and abs(cbbf.z) < TOL, (
            f"CenterOfBoundBox: expected (0,0,0), got ({cbbf.x}, {cbbf.y}, {cbbf.z})"
        )
    
        # Volume check (base minus rectangular through cut)
        expected_final_vol = expected_vol2
        # Use a small absolute tolerance because numbers are tiny in these units.
        assert abs(volf - expected_final_vol) < 5e-6, f"Volume: expected {expected_final_vol}, got {volf}"
    
        # Sanity: no cylindrical faces expected from a rectangular cut
        assert final.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {final.faces('%Cylinder').size()}"
    
        # Face count sanity: a box (6) with a rectangular through-hole adds faces (should be 10 total)
        # Through-cut (rect) typically results in 10 faces: 4 outer sides + 2 outer (top/bottom) + 4 inner walls.
        face_count = final.faces().size()
        assert face_count == 10, f"Face count: expected 10 for box with through rectangular cut, got {face_count}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00002298/gpt_generated.stl')
