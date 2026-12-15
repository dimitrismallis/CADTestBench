import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        TOL = 1e-3
    
        # Parameters
        h = 0.6
        d = 1.5
        r = d / 2.0
        t_shell = 0.075  # inward
        expected_outer_vol = math.pi * (r ** 2) * h
    
        # --- Step 1: Create cylinder (solid) ---
        result = cq.Workplane("XY").cylinder(h, r)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        print("[Step 1 - Solid cylinder]")
        print(f"  BoundingBox (xlen, ylen, zlen): ({bb1.xlen:.4f}, {bb1.ylen:.4f}, {bb1.zlen:.4f}) expected ({d:.4f}, {d:.4f}, {h:.4f})")
        print(f"  BoundingBox zmin/zmax: ({bb1.zmin:.4f}, {bb1.zmax:.4f}) expected approx ({-h/2:.4f}, {h/2:.4f}) (centered by default)")
        print(f"  Volume: {s1.Volume():.6f} expected {expected_outer_vol:.6f}")
        print(f"  Faces total: {result.faces().size()} expected 3 (top, bottom, lateral)")
        print(f"  Cylindrical faces: {result.faces('%Cylinder').size()} expected 1")
        print("  " + ("PASS" if (abs(bb1.xlen - d) < 1e-6 and abs(bb1.zlen - h) < 1e-6 and abs(s1.Volume() - expected_outer_vol) / expected_outer_vol < 1e-6) else "MISMATCH"))
    
        # --- Step 2: Shell top face inward by 0.075 (open top) ---
        result = result.faces(">Z").shell(-t_shell)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        print("[Step 2 - Shell inward from top face]")
        print(f"  BoundingBox (xlen, ylen, zlen): ({bb2.xlen:.4f}, {bb2.ylen:.4f}, {bb2.zlen:.4f}) expected unchanged outer dims ({d:.4f}, {d:.4f}, {h:.4f})")
        print(f"  Volume: {s2.Volume():.6f} expected < {expected_outer_vol:.6f} (hollowed)")
        print(f"  Faces total: {result.faces().size()} expected > 3 (inner faces added)")
        print(f"  Cylindrical faces: {result.faces('%Cylinder').size()} expected 2 (outer + inner)")
        print("  " + ("PASS" if (abs(bb2.xlen - d) < 1e-6 and abs(bb2.zlen - h) < 1e-6 and s2.Volume() < expected_outer_vol and result.faces('%Cylinder').size() == 2) else "MISMATCH"))
    
        # --- Step 3: Translate so base is centered at origin (base center at (0,0,0)) ---
        # After Step 1/2, cylinder is centered about Z=0, so base is at z=-h/2.
        # Translate up by +h/2 so zmin becomes 0; this keeps X,Y centered as well.
        result = result.translate((0, 0, h / 2.0))
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        ctr3 = s3.Center()
        print("[Step 3 - Translate so base at Z=0, centered in X/Y]")
        print(f"  BoundingBox zmin/zmax: ({bb3.zmin:.4f}, {bb3.zmax:.4f}) expected (0.0000, {h:.4f})")
        print(f"  BoundingBox (xlen, ylen, zlen): ({bb3.xlen:.4f}, {bb3.ylen:.4f}, {bb3.zlen:.4f}) expected ({d:.4f}, {d:.4f}, {h:.4f})")
        print(f"  Solid center (global): ({ctr3.x:.4f}, {ctr3.y:.4f}, {ctr3.z:.4f}) expected approx (0,0,~{h/2:.4f}) (not exactly due to hollow)")
        print("  " + ("PASS" if (abs(bb3.zmin - 0.0) < TOL and abs(bb3.zmax - h) < TOL and abs(bb3.xlen - d) < 1e-6 and abs(bb3.ylen - d) < 1e-6) else "MISMATCH"))
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - d) < 1e-6, f"X size: expected {d}, got {bb.xlen}"
        assert abs(bb.ylen - d) < 1e-6, f"Y size: expected {d}, got {bb.ylen}"
        assert abs(bb.zlen - h) < 1e-6, f"Z size: expected {h}, got {bb.zlen}"
    
        # Placement: base at origin (zmin==0) and centered in X/Y
        assert abs(bb.zmin - 0.0) < TOL, f"Base zmin: expected 0, got {bb.zmin}"
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax) / 2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Y center: expected 0, got {(bb.ymin + bb.ymax) / 2.0}"
    
        # Shell evidence: volume reduced and two cylindrical faces (outer+inner)
        vol = final.Volume()
        assert vol < expected_outer_vol * (1 - 1e-6), f"Volume should be reduced by shelling: outer {expected_outer_vol}, got {vol}"
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (outer+inner), got {cyl_faces}"
    
        # Shell thickness sanity: inner radius should be approx r - t_shell -> infer from volume approximately is hard;
        # instead ensure inner cylinder exists by checking circular edges count at top opening likely >= 1.
        circ_edges = result.edges("%Circle").size()
        assert circ_edges >= 2, f"Circular edges: expected at least 2 (bottom outer + top opening outer/inner etc.), got {circ_edges}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00520675/gpt_generated.stl')
