import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _report(wp: cq.Workplane, label: str, expected_bb=None, expected_vol=None):
        s = wp.val()
        bb = s.BoundingBox()
        vol = s.Volume()
        faces = wp.faces().size()
        cyl_faces = wp.faces("%Cylinder").size()
        plane_faces = wp.faces("%Plane").size()
    
        print(f"{label} BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f} | "
              f"xmin={bb.xmin:.3f}, xmax={bb.xmax:.3f}, ymin={bb.ymin:.3f}, ymax={bb.ymax:.3f}, zmin={bb.zmin:.3f}, zmax={bb.zmax:.3f}")
        print(f"{label} Volume: {vol:.3f}")
        print(f"{label} Faces: total={faces}, %Plane={plane_faces}, %Cylinder={cyl_faces}")
    
        if expected_bb is not None:
            ex, ey, ez = expected_bb
            ok = (abs(bb.xlen - ex) < 1e-3) and (abs(bb.ylen - ey) < 1e-3) and (abs(bb.zlen - ez) < 1e-3)
            print(f"{label} Expected BB lens: x={ex:.3f}, y={ey:.3f}, z={ez:.3f} -> {'PASS' if ok else 'MISMATCH'}")
    
        if expected_vol is not None:
            rel_err = abs(vol - expected_vol) / expected_vol if expected_vol != 0 else abs(vol - expected_vol)
            print(f"{label} Expected Volume: {expected_vol:.3f} (rel_err={rel_err:.6f}) -> {'PASS' if rel_err < 1e-4 else 'MISMATCH'}")
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        r1 = 15.0
        h1 = 30.0
    
        r2 = 8.0
        h2 = h1
    
        r3 = 20.0
        h3 = 15.0
    
        r_hole = 2.0
    
        # --- Step 1: Cylinder 1 ---
        result = cq.Workplane("XY").cylinder(h1, r1)
    
        # --- Debug: Step 1 ---
        expected_bb1 = (2 * r1, 2 * r1, h1)
        expected_vol1 = math.pi * (r1**2) * h1
        _report(result, "[Step 1 - Cylinder 1]", expected_bb=expected_bb1, expected_vol=expected_vol1)
    
        # --- Step 2: Cylinder 2 (same height, smaller radius), coincident with base center ---
        # Since h2 == h1 and both are centered on Z=0, their bases coincide automatically.
        c2 = cq.Workplane("XY").cylinder(h2, r2)
        result = result.union(c2)
    
        # --- Debug: Step 2 ---
        expected_bb2 = (2 * r1, 2 * r1, h1)
        expected_vol2 = expected_vol1  # c2 is fully inside c1
        _report(result, "[Step 2 - Union Cylinder 2]", expected_bb=expected_bb2, expected_vol=expected_vol2)
    
        # --- Step 3: Cylinder 3 (shorter, larger radius) attached to top of cylinder 2 ---
        z3_center = (h2 / 2.0) + (h3 / 2.0)
        c3 = cq.Workplane("XY").cylinder(h3, r3).translate((0, 0, z3_center))
        result = result.union(c3)
    
        # --- Debug: Step 3 ---
        expected_zmin = -h1 / 2.0
        expected_zmax = (h2 / 2.0) + h3
        expected_height3 = expected_zmax - expected_zmin
        expected_bb3 = (2 * r3, 2 * r3, expected_height3)
        expected_vol3 = expected_vol1 + (math.pi * (r3**2) * h3)
        _report(result, "[Step 3 - Union Cylinder 3]", expected_bb=expected_bb3, expected_vol=expected_vol3)
    
        # --- Step 4: Center cut-out through all cylinders ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(2 * r_hole)
    
        # --- Debug: Step 4 ---
        expected_vol4 = expected_vol3 - (math.pi * (r_hole**2) * expected_height3)
        _report(result, "[Step 4 - Through-hole]", expected_bb=expected_bb3, expected_vol=expected_vol4)
    
        # --- Final object verification ---
        TOL = 1e-3
        s = result.val()
        bb = s.BoundingBox()
    
        # Overall BB
        assert abs(bb.xlen - 2 * r3) < TOL, f"X size: expected {2*r3}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * r3) < TOL, f"Y size: expected {2*r3}, got {bb.ylen}"
        assert abs(bb.zmin - (-h1 / 2.0)) < TOL, f"zmin: expected {-h1/2.0}, got {bb.zmin}"
        assert abs(bb.zmax - ((h2 / 2.0) + h3)) < TOL, f"zmax: expected {(h2/2.0)+h3}, got {bb.zmax}"
        assert abs(bb.zlen - expected_height3) < TOL, f"Z size: expected {expected_height3}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume
        final_vol = s.Volume()
        assert abs(final_vol - expected_vol4) / expected_vol4 < 5e-4, (
            f"Volume: expected {expected_vol4}, got {final_vol}"
        )
    
        # Hole existence via inside/outside sampling:
        # Point on axis should be in the hole => not inside solid
        assert s.isInside((0, 0, 0), tolerance=1e-6) is False, "Hole check: expected (0,0,0) to be empty (inside hole), but it's inside solid"
        # Point just outside hole but within r1 at z=0 should be inside solid
        assert s.isInside((r_hole + 1.0, 0, 0), tolerance=1e-6) is True, (
            f"Hole check: expected point at radius {r_hole+1.0} to be inside solid material"
        )
    
        # Cylindrical faces should include at least: outer of c1, outer of c3, and inner hole wall
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count >= 3, f"Cylindrical faces: expected >=3 (two outers + hole), got {cyl_face_count}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00003763/gpt_generated.stl')
