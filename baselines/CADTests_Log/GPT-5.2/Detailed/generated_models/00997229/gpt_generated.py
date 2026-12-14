import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (given) ---
        L = 0.848067
        W = 0.197368
        d_small = 0.157782
        d_large = 0.196626
        d_hole = 0.094737
    
        # Not specified in prompt: thickness
        T = 0.0592105
    
        r_small = d_small / 2.0
        r_large = d_large / 2.0
    
        x_left = -L / 2.0
        x_right = L / 2.0
    
        # --- Step 1: Build 2D outline face as a union of rectangle + two circles (pending wires then combine) ---
        # Note: This uses 2D face construction rather than 3D union.
        outline2d = (
            cq.Workplane("XY")
            .rect(L, W)                      # first wire
            .center(x_left, 0).circle(r_small)   # second wire (left end)
            .center(-x_left + x_right, 0)        # move from left center to right center: delta = L
            .circle(r_large)                    # third wire (right end)
            .combine()
        )
    
        # --- Debug: Step 1 ---
        f1 = outline2d.val()
        bb1 = f1.BoundingBox()
        exp_xlen = L + r_small + r_large
        exp_ylen = max(W, d_small, d_large)
        print(f"[Step 1 - 2D outline face] BB xlen={bb1.xlen:.6f}, ylen={bb1.ylen:.6f}, zlen={bb1.zlen:.6f}")
        print(f"[Step 1 - 2D outline face] Expected approx xlen={exp_xlen:.6f}, ylen={exp_ylen:.6f}")
        print(f"[Step 1 - 2D outline face] Area={f1.Area():.9f}")
        print(f"[Step 1 - 2D outline face] Faces on stack={outline2d.faces().size()} (expected: 1)")
        print(f"[Step 1 - 2D outline face] PASS={outline2d.faces().size()==1 and abs(bb1.xlen-exp_xlen)<5e-4 and abs(bb1.ylen-exp_ylen)<5e-4}")
    
        # --- Step 2: Extrude to 3D blank ---
        blank = outline2d.extrude(T)
    
        # --- Debug: Step 2 ---
        s2 = blank.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        print(f"[Step 2 - Extruded blank] BB xlen={bb2.xlen:.6f}, ylen={bb2.ylen:.6f}, zlen={bb2.zlen:.6f}")
        print(f"[Step 2 - Extruded blank] Expected approx xlen={exp_xlen:.6f}, ylen={exp_ylen:.6f}, zlen={T:.6f}")
        print(f"[Step 2 - Extruded blank] Volume={vol2:.9f}")
        print(f"[Step 2 - Extruded blank] Faces={blank.faces().size()} (expected: >=6)")
        print(f"[Step 2 - Extruded blank] PASS={abs(bb2.zlen - T) < 1e-6}")
    
        # --- Step 3: Cut two through holes at centers of the end circles ---
        result = (
            blank
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(x_left, 0.0), (x_right, 0.0)])
            .hole(d_hole)
        )
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        vol3 = s3.Volume()
        cyl_faces = result.faces("%Cylinder").size()
        circ_edges = result.edges("%Circle").size()
        print(f"[Step 3 - Holes] BB xlen={bb3.xlen:.6f}, ylen={bb3.ylen:.6f}, zlen={bb3.zlen:.6f}")
        print(f"[Step 3 - Holes] Volume={vol3:.9f} (should be < blank)")
        print(f"[Step 3 - Holes] Cylindrical faces={cyl_faces} (>=2 expected, may be split)")
        print(f"[Step 3 - Holes] Circular edges={circ_edges} (>=4 expected)")
        print(f"[Step 3 - Holes] PASS={vol3 < vol2 and circ_edges >= 4}")
    
        # --- Final object verification ---
        TOL = 1e-5
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - exp_xlen) < 5e-4, f"Overall X length: expected ~{exp_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - exp_ylen) < 5e-4, f"Overall Y width: expected ~{exp_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall thickness Z: expected {T}, got {bb.zlen}"
    
        # holes presence
        assert result.edges("%Circle").size() >= 4, (
            f"Expected at least 4 circular edges from 2 thru-holes, got {result.edges('%Circle').size()}"
        )
        assert result.faces("%Cylinder").size() >= 2, (
            f"Expected at least 2 cylindrical faces from 2 holes, got {result.faces('%Cylinder').size()}"
        )
    
        # volume reduction check
        expected_removed = 2.0 * math.pi * (d_hole / 2.0) ** 2 * T
        removed = vol2 - result.val().Volume()
        assert removed > 0, f"Expected positive removed volume from holes, got {removed}"
        assert abs(removed - expected_removed) / expected_removed < 0.10, (
            f"Removed volume: expected ~{expected_removed}, got {removed}"
        )
    
        # line intersection checks at hole centers
        shape = result.val()
        z_start = bb.zmin - 10 * T
        hits_left = shape.facesIntersectedByLine((x_left, 0.0, z_start), (0, 0, 1))
        hits_right = shape.facesIntersectedByLine((x_right, 0.0, z_start), (0, 0, 1))
        assert len(hits_left) >= 2, f"Left hole: expected >=2 faces hit, got {len(hits_left)}"
        assert len(hits_right) >= 2, f"Right hole: expected >=2 faces hit, got {len(hits_right)}"
    
        # symmetry about XZ plane
        com = cq.Shape.centerOfMass(shape)
        assert abs(com.y) < 1e-6, f"Expected COM.y ~0, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00997229/gpt_generated.stl')
