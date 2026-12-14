import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        R_outer = 30.0
        wall = 2.0
        R_inner = R_outer - wall
        angle_deg = 50.0
        H = 12.0
    
        theta = math.radians(angle_deg)
        a = -theta / 2.0
        b =  theta / 2.0
        mid = 0.0
    
        # Outer sector arc points
        p1 = (R_outer * math.cos(a),   R_outer * math.sin(a))
        pm = (R_outer * math.cos(mid), R_outer * math.sin(mid))
        p2 = (R_outer * math.cos(b),   R_outer * math.sin(b))
    
        # --- Step 1: Outer circular sector sketch + extrude ---
        outer = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(p1[0], p1[1])
            .threePointArc(pm, p2)
            .lineTo(0, 0)
            .close()
            .extrude(H)
        )
    
        # --- Debug: Step 1 ---
        s1 = outer.val()
        bb1 = s1.BoundingBox()
        outer_sector_area = 0.5 * (R_outer**2) * theta
        expected_vol1 = outer_sector_area * H
        print("[Step 1 - Outer sector extrude]")
        print(f"  BoundingBox (x,y,z) = ({bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f})")
        print(f"  Expected zlen ~ {H:.3f}")
        print(f"  Volume = {s1.Volume():.3f}, expected ~ {expected_vol1:.3f}")
        print(f"  Faces count = {outer.faces().size()} (expected: 5)")
        print(f"  Cylindrical faces = {outer.faces('%Cylinder').size()} (expected: 1)")
        print("  " + ("PASS" if abs(s1.Volume() - expected_vol1) / expected_vol1 < 1e-6 else "MISMATCH"))
    
        # Inner sector arc points
        p1i = (R_inner * math.cos(a),   R_inner * math.sin(a))
        pmi = (R_inner * math.cos(mid), R_inner * math.sin(mid))
        p2i = (R_inner * math.cos(b),   R_inner * math.sin(b))
    
        # --- Step 2: Inner sector cut from top face, keeping origin projected (0,0) ---
        result = (
            outer
            .faces(">Z").workplane(centerOption="ProjectedOrigin")
            .moveTo(0, 0)
            .lineTo(p1i[0], p1i[1])
            .threePointArc(pmi, p2i)
            .lineTo(0, 0)
            .close()
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        inner_sector_area = 0.5 * (R_inner**2) * theta
        expected_vol2 = (outer_sector_area - inner_sector_area) * H
        print("[Step 2 - Inner sector cut]")
        print(f"  BoundingBox (x,y,z) = ({bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f})")
        print(f"  Expected zlen ~ {H:.3f}")
        print(f"  Volume = {s2.Volume():.3f}, expected ~ {expected_vol2:.3f}")
        print(f"  Cylindrical faces = {result.faces('%Cylinder').size()} (expected: 2)")
        print("  " + ("PASS" if abs(s2.Volume() - expected_vol2) / expected_vol2 < 0.05 else "MISMATCH"))
    
        # --- Final object verification ---
        TOL = 1e-2
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.zlen - H) < TOL, f"Z height: expected {H}, got {bb.zlen}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (inner+outer), got {cyl_faces}"
    
        expected_vol = (0.5 * theta * (R_outer**2 - R_inner**2)) * H
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.03, f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.3%})"
    
        # Hollow vs wall checks (use points on +X mid-angle)
        assert not solid.isInside((R_inner * 0.5, 0, H/2)), "Interior should be hollow but point is inside solid"
        assert solid.isInside((R_inner + wall * 0.5, 0, H/2)), "Wall should be solid but point is outside solid"
    
        # Symmetry about XZ plane: bbox y-extents should be symmetric
        assert abs(bb.ymax + bb.ymin) < 1e-6, f"Y symmetry: expected ymax≈-ymin, got ymin={bb.ymin}, ymax={bb.ymax}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00684841/gpt_generated.stl')
