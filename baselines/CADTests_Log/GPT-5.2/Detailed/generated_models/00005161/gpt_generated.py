import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _print_state(tag: str, wp: cq.Workplane, expected_dims=None, expected_vol=None):
        solid = wp.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        face_count = wp.faces().size()
        cyl_faces = wp.faces("%Cylinder").size()
        plane_faces = wp.faces("%Plane").size()
    
        print(f"[{tag}] BoundingBox (xlen, ylen, zlen) = ({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f})")
        if expected_dims:
            ex, ey, ez = expected_dims
            ok_dims = (abs(bb.xlen - ex) < 1e-4 and abs(bb.ylen - ey) < 1e-4 and abs(bb.zlen - ez) < 1e-4)
            print(f"[{tag}] Expected dims              = ({ex:.6f}, {ey:.6f}, {ez:.6f})")
            print(f"[{tag}] Dims check               = {'PASS' if ok_dims else 'MISMATCH'}")
    
        print(f"[{tag}] Volume                   = {vol:.9f}")
        if expected_vol is not None:
            ok_vol = abs(vol - expected_vol) / max(expected_vol, 1e-12) < 0.01
            print(f"[{tag}] Expected volume          = {expected_vol:.9f}")
            print(f"[{tag}] Volume check (1%)        = {'PASS' if ok_vol else 'MISMATCH'}")
    
        print(f"[{tag}] Faces total              = {face_count}")
        print(f"[{tag}] Faces %Cylinder          = {cyl_faces}")
        print(f"[{tag}] Faces %Plane             = {plane_faces}")
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as provided)
        d1 = 0.38527
        h1 = 0.256849
        r1 = d1 / 2.0
    
        d2 = 0.256849
        h2 = 0.493151
        r2 = d2 / 2.0
    
        # --- Step 1: First cylinder (base on XY at z=0) ---
        cyl1 = cq.Workplane("XY").circle(r1).extrude(h1)
    
        # --- Debug: Step 1 ---
        expected_vol1 = math.pi * (r1 ** 2) * h1
        _print_state(
            "Step 1 - Cylinder 1",
            cyl1,
            expected_dims=(d1, d1, h1),
            expected_vol=expected_vol1
        )
    
        # --- Step 2: Second cylinder stacked on top of first, coaxial ---
        # Create a workplane at the top of cyl1 and extrude cyl2 upward
        result = cyl1.faces(">Z").workplane(centerOption="CenterOfMass").circle(r2).extrude(h2)
    
        # --- Debug: Step 2 ---
        total_h = h1 + h2
        expected_vol_total = expected_vol1 + (math.pi * (r2 ** 2) * h2)
        _print_state(
            "Step 2 - Union with Cylinder 2 (stacked)",
            result,
            expected_dims=(d1, d1, total_h),
            expected_vol=expected_vol_total
        )
        # Feature-specific debug:
        # Stacked cylinders should yield 2 cylindrical side faces (one for each diameter)
        print(f"[Step 2 - Union with Cylinder 2 (stacked)] Expected %Cylinder faces ~= 2")
        print(f"[Step 2 - Union with Cylinder 2 (stacked)] Cylinder face check = "
              f"{'PASS' if result.faces('%Cylinder').size() == 2 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box checks
        assert abs(bb.xlen - d1) < TOL, f"X size: expected {d1}, got {bb.xlen}"
        assert abs(bb.ylen - d1) < TOL, f"Y size: expected {d1}, got {bb.ylen}"
        assert abs(bb.zlen - (h1 + h2)) < TOL, f"Z size: expected {h1+h2}, got {bb.zlen}"
    
        # Base at z=0 and top at z=h1+h2 (within tolerance)
        assert abs(bb.zmin - 0.0) < TOL, f"zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - (h1 + h2)) < TOL, f"zmax: expected {h1+h2}, got {bb.zmax}"
    
        # Volume check (sum of two cylinders; no overlap due to stacking)
        expected_vol = math.pi * (r1 ** 2) * h1 + math.pi * (r2 ** 2) * h2
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected ~{expected_vol}, got {actual_vol}"
        )
    
        # Solid count
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Side faces: should have 2 cylindrical faces (one per diameter section)
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count == 2, f"Expected 2 cylindrical faces, got {cyl_face_count}"
    
        # Planar faces: bottom + 2 annular/flat faces at step + top = typically 3 planar faces
        # (bottom of cyl1, top of cyl2, and the shoulder annulus at z=h1)
        plane_face_count = result.faces("%Plane").size()
        assert plane_face_count == 3, f"Expected 3 planar faces, got {plane_face_count}"
    
        # Center of mass should be on the Z axis (x≈0, y≈0) due to symmetry
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6 and abs(com.y) < 1e-6, f"COM XY: expected near (0,0), got ({com.x},{com.y})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00005161/gpt_generated.stl')
