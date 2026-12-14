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
        # Parameters (mm)
        cyl_d = 40.0
        cyl_r = cyl_d / 2.0
        cyl_h = 30.0
    
        # Octagon hole (regular), polygon(8, diameter) uses circumdiameter
        oct_d = 18.0  # must be < cyl_d
        oct_r = oct_d / 2.0
    
        TOL = 1e-2
    
        # --- Step 1: Cylinder (circle sketch -> extrude) ---
        result = cq.Workplane("XY").circle(cyl_r).extrude(cyl_h)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        vol1 = solid1.Volume()
        expected_vol1 = math.pi * (cyl_r ** 2) * cyl_h
        print(f"[Step 1 - Cylinder] BoundingBox (x,y,z)=({bb1.xlen:.3f},{bb1.ylen:.3f},{bb1.zlen:.3f}) expected≈({cyl_d:.3f},{cyl_d:.3f},{cyl_h:.3f})")
        print(f"[Step 1 - Cylinder] Volume={vol1:.3f} expected≈{expected_vol1:.3f}")
        print(f"[Step 1 - Cylinder] Faces total={result.faces().size()} (expected: 3 for a simple cylinder)")
        print(f"[Step 1 - Cylinder] Cylindrical faces={result.faces('%Cylinder').size()} (expected: 1)")
        print(f"[Step 1 - Cylinder] PASS/MISMATCH: "
              f"{'PASS' if (abs(bb1.xlen-cyl_d)<0.05 and abs(bb1.ylen-cyl_d)<0.05 and abs(bb1.zlen-cyl_h)<TOL and abs(vol1-expected_vol1)/expected_vol1<0.01) else 'MISMATCH'}")
    
        # --- Step 2: Octagonal hole (sketch octagon on top -> cut through) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").polygon(8, oct_d).cutThruAll()
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
    
        # Regular octagon area given circumradius R: A = (n/2)*R^2*sin(2*pi/n), n=8
        oct_area = (8.0 / 2.0) * (oct_r ** 2) * math.sin(2.0 * math.pi / 8.0)
        expected_vol2 = expected_vol1 - oct_area * cyl_h
    
        print(f"[Step 2 - Oct hole] BoundingBox (x,y,z)=({bb2.xlen:.3f},{bb2.ylen:.3f},{bb2.zlen:.3f}) expected≈({cyl_d:.3f},{cyl_d:.3f},{cyl_h:.3f})")
        print(f"[Step 2 - Oct hole] Volume={vol2:.3f} expected≈{expected_vol2:.3f} (cyl - oct_prism)")
        print(f"[Step 2 - Oct hole] Faces total={result.faces().size()} (note: depends on kernel splitting; observed often 11)")
        print(f"[Step 2 - Oct hole] Cylindrical faces={result.faces('%Cylinder').size()} (expected: 1 outer cylinder)")
        print(f"[Step 2 - Oct hole] Planar faces={result.faces('%Plane').size()} (expected: >=10 = top+bot(2)+8 hole walls)")
        print(f"[Step 2 - Oct hole] PASS/MISMATCH: "
              f"{'PASS' if (abs(bb2.xlen-cyl_d)<0.05 and abs(bb2.ylen-cyl_d)<0.05 and abs(bb2.zlen-cyl_h)<TOL and abs(vol2-expected_vol2)/expected_vol2<0.02) else 'MISMATCH'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        # Overall bounding box should match cylinder dimensions
        assert abs(bb.xlen - cyl_d) < 0.05, f"X size: expected {cyl_d}, got {bb.xlen}"
        assert abs(bb.ylen - cyl_d) < 0.05, f"Y size: expected {cyl_d}, got {bb.ylen}"
        assert abs(bb.zlen - cyl_h) < TOL, f"Z size: expected {cyl_h}, got {bb.zlen}"
    
        # Ensure a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check vs analytical expectation
        assert abs(vol - expected_vol2) / expected_vol2 < 0.02, f"Volume: expected ~{expected_vol2}, got {vol}"
    
        # Outer curved surface should still exist
        assert result.faces("%Cylinder").size() == 1, (
            f"Cylindrical faces: expected 1 (outer wall), got {result.faces('%Cylinder').size()}"
        )
    
        # The octagonal hole creates 8 planar side faces inside (extrusion of polygon creates planar faces).
        # Planar faces should be at least 10: top+bottom (2) + 8 interior faces.
        planar_ct = result.faces("%Plane").size()
        assert planar_ct >= 10, f"Planar faces: expected at least 10 (2 caps + 8 hole walls), got {planar_ct}"
    
        # Through-hole verification using isInside at multiple points:
        # (a) center point must be in void
        assert not solid.isInside((0, 0, cyl_h / 2.0), tolerance=1e-6), (
            "Center point expected to be in octagonal through-hole (not inside solid), but isInside returned True"
        )
    
        # (b) point near outer wall must be inside material
        assert solid.isInside((cyl_r - 1.0, 0, cyl_h / 2.0), tolerance=1e-6), (
            "Point near outer radius expected inside solid, but isInside returned False"
        )
    
        # (c) point between octagon and cylinder must be inside material.
        # Use a radius slightly larger than the octagon circumradius but well inside cylinder.
        mid_r = oct_r + 2.0
        assert mid_r < cyl_r - 1.0, f"Bad test point: mid_r={mid_r} must be inside cylinder"
        assert solid.isInside((mid_r, 0, cyl_h / 2.0), tolerance=1e-6), (
            f"Point at r={mid_r} expected inside solid (outside hole, inside cylinder), but isInside returned False"
        )
    
        # (d) point within octagon (close to center) must be outside.
        # Any small radius should be inside the octagon void.
        assert not solid.isInside((1.0, 0, cyl_h / 2.0), tolerance=1e-6), (
            "Point near center expected in hole void, but isInside returned True"
        )
    
        # Heuristic confirmation: there should be 8 interior planar faces whose centers lie near the hole radius.
        # Collect planar faces and count those with center radius between (oct_r*0.4 .. oct_r*1.2) and z near mid-height.
        hole_wall_like = 0
        for f in result.faces("%Plane").vals():
            c = f.Center()
            r_xy = math.hypot(c.x, c.y)
            if (oct_r * 0.4) <= r_xy <= (oct_r * 1.2) and (bb.zmin + 1.0) <= c.z <= (bb.zmax - 1.0):
                hole_wall_like += 1
        # This should be at least 8; could be more if faces split, but typically exactly 8.
        assert hole_wall_like >= 8, f"Interior octagon wall faces: expected >=8, got {hole_wall_like}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00997536/gpt_generated.stl')
