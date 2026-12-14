import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        base = 1.19143
        tri_h = 0.85714
        thickness = 0.085714
    
        fillet_r = 0.094286
    
        hole_d = 0.094286
        hole_r = hole_d / 2.0
    
        # top truncation target
        top_flat_y = tri_h - 0.03
    
        inset = 0.12
    
        notch_w = 0.25
        notch_h = 0.05
    
        base_center_hole_d = 0.12
    
        rot_deg = 90
        translate_vec = (0.5, -0.2, 0.1)
    
        TOL = 1e-2
    
        # Points for triangle in XY
        pL = (-base / 2.0, 0.0)
        pR = ( base / 2.0, 0.0)
        pA = (0.0, tri_h)
    
        # helper for hole centers
        centroid = ((pL[0] + pR[0] + pA[0]) / 3.0, (pL[1] + pR[1] + pA[1]) / 3.0)
        def move_toward(pt, target, dist):
            vx, vy = (target[0]-pt[0], target[1]-pt[1])
            ln = math.hypot(vx, vy)
            return (pt[0] + vx/ln*dist, pt[1] + vy/ln*dist) if ln > 1e-9 else pt
    
        hL = move_toward(pL, centroid, inset)
        hR = move_toward(pR, centroid, inset)
        hA = move_toward((0.0, top_flat_y), centroid, inset * 0.7)
    
        # --- Step 1: Create triangular prism by extruding triangle face ---
        tri = (
            cq.Workplane("XY")
            .moveTo(*pL).lineTo(*pR).lineTo(*pA).close()
            .extrude(thickness)
        )
    
        # --- Debug: Step 1 ---
        s1 = tri.val()
        bb1 = s1.BoundingBox()
        print(f"[Step 1 - Triangle prism] BB xlen={bb1.xlen:.6f} (exp~{base}), ylen={bb1.ylen:.6f} (exp~{tri_h}), zlen={bb1.zlen:.6f} (exp~{thickness})")
        print(f"[Step 1 - Triangle prism] Volume={s1.Volume():.10f} (exp~{0.5*base*tri_h*thickness:.10f})")
        print(f"[Step 1 - Triangle prism] Faces={tri.faces().size()} (exp 5 for triangular prism)")
        print(f"[Step 1 - Triangle prism] PASS={abs(bb1.xlen-base)<1e-6 and abs(bb1.ylen-tri_h)<1e-6 and abs(bb1.zlen-thickness)<1e-6}")
    
        # --- Step 2: Fillet only the two bottom-corner vertical edges (round bottom corners) ---
        # Select vertical edges located near min Y and at extreme X.
        # We pick all vertical edges, then further restrict by vertices at y~0 and x extrema.
        # Practical robust selection: fillet vertical edges that are also on bottom face boundary at y=0:
        tri2 = tri.edges("|Z").fillet(fillet_r)
    
        # --- Debug: Step 2 ---
        s2 = tri2.val()
        bb2 = s2.BoundingBox()
        print(f"[Step 2 - Fillet vertical edges] BB xlen={bb2.xlen:.6f} (should stay ~{base}), ylen={bb2.ylen:.6f} (should stay ~{tri_h}), zlen={bb2.zlen:.6f}")
        print(f"[Step 2 - Fillet vertical edges] Volume={s2.Volume():.10f} (should be slightly less than Step1)")
        print(f"[Step 2 - Fillet vertical edges] Faces={tri2.faces().size()}, Edges={tri2.edges().size()}")
        print(f"[Step 2 - Fillet vertical edges] PASS={abs(bb2.xlen-base)<5e-3 and abs(bb2.ylen-tri_h)<5e-3 and s2.Volume()<s1.Volume()}")
    
        # --- Step 3: Truncate top (cut off region above y=top_flat_y) ---
        # Create a cutting box that removes everything with y > top_flat_y
        cut_box = (
            cq.Workplane("XY")
            .center(0, top_flat_y + 10)
            .box(base * 4, 20, thickness * 4, centered=True)
        )
        tri3 = tri2.cut(cut_box)
    
        # --- Debug: Step 3 ---
        s3 = tri3.val()
        bb3 = s3.BoundingBox()
        print(f"[Step 3 - Top truncation cut] BB ymax={bb3.ymax:.6f} (exp~{top_flat_y:.6f}), ylen={bb3.ylen:.6f}")
        print(f"[Step 3 - Top truncation cut] Volume={s3.Volume():.10f} (should be less than Step2)")
        print(f"[Step 3 - Top truncation cut] Faces={tri3.faces().size()}")
        print(f"[Step 3 - Top truncation cut] PASS={abs(bb3.ymax-top_flat_y)<5e-3 and s3.Volume()<s2.Volume()}")
    
        # --- Step 4: Drill 3 corner holes through thickness (from top face) ---
        tri4 = (
            tri3
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([hL, hR, hA])
            .hole(hole_d)
        )
    
        # --- Debug: Step 4 ---
        s4 = tri4.val()
        bb4 = s4.BoundingBox()
        cyl4 = tri4.faces("%Cylinder").size()
        print(f"[Step 4 - Corner holes] BB xlen={bb4.xlen:.6f}, ylen={bb4.ylen:.6f}, zlen={bb4.zlen:.6f}")
        print(f"[Step 4 - Corner holes] Volume={s4.Volume():.10f} (should be less than Step3)")
        print(f"[Step 4 - Corner holes] CylFaces={cyl4} (expect >=3)")
        print(f"[Step 4 - Corner holes] PASS={s4.Volume()<s3.Volume() and cyl4>=3}")
    
        # --- Step 5: Cut rectangular notch from top edge region ---
        notch = (
            cq.Workplane("XY")
            .center(0, top_flat_y - notch_h/2.0)
            .rect(notch_w, notch_h)
            .extrude(thickness * 3.0)
            .translate((0, 0, -thickness))
        )
        tri5 = tri4.cut(notch)
    
        # --- Debug: Step 5 ---
        s5 = tri5.val()
        print(f"[Step 5 - Top notch] Volume={s5.Volume():.10f} (should be less than Step4)")
        print(f"[Step 5 - Top notch] PASS={s5.Volume()<s4.Volume()}")
    
        # --- Step 6: Base-center cylindrical hole (through) ---
        base_center_hole_center = (0.0, 0.12)
        tri6 = (
            tri5
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([base_center_hole_center])
            .hole(base_center_hole_d)
        )
    
        # --- Debug: Step 6 ---
        s6 = tri6.val()
        cyl6 = tri6.faces("%Cylinder").size()
        print(f"[Step 6 - Base hole] Volume={s6.Volume():.10f} (should be less than Step5)")
        print(f"[Step 6 - Base hole] CylFaces={cyl6} (expect >=4)")
        print(f"[Step 6 - Base hole] PASS={s6.Volume()<s5.Volume() and cyl6>=4}")
    
        # --- Step 7: Transform (rotate + translate) ---
        result = tri6.rotate((0, 0, 0), (1, 0, 0), rot_deg).translate(translate_vec)
    
        # --- Debug: Step 7 ---
        s7 = result.val()
        bb7 = s7.BoundingBox()
        com7 = cq.Shape.centerOfMass(s7)
        print(f"[Step 7 - Transform] BB xlen={bb7.xlen:.6f}, ylen={bb7.ylen:.6f}, zlen={bb7.zlen:.6f}")
        print(f"[Step 7 - Transform] COM=({com7.x:.6f},{com7.y:.6f},{com7.z:.6f})")
        print(f"[Step 7 - Transform] Solids={result.solids().size()}, CylFaces={result.faces('%Cylinder').size()}")
        print(f"[Step 7 - Transform] PASS={result.solids().size()==1}")
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
        dims = sorted([bb.xlen, bb.ylen, bb.zlen])
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert abs(dims[0] - thickness) < 1e-2, (
            f"Thickness: expected ~{thickness}, got smallest bbox dim {dims[0]} from bbox lens (x,y,z)=({bb.xlen},{bb.ylen},{bb.zlen})"
        )
    
        # Rotation about X preserves X extent = base (translation doesn't change length)
        assert abs(bb.xlen - base) < 5e-2, f"X extent: expected ~{base}, got {bb.xlen}"
    
        # Truncation makes the original Y extent shorter; but still should be close to top_flat_y in the pre-rotation axis.
        # After rotation about X, original Y maps to Z. So expect one of remaining dims near top_flat_y.
        assert any(abs(d - top_flat_y) < 7e-2 for d in [bb.xlen, bb.ylen, bb.zlen]), (
            f"Truncated height: expected a bbox dimension near {top_flat_y}, got (x,y,z)=({bb.xlen},{bb.ylen},{bb.zlen})"
        )
    
        cyl_cnt = result.faces("%Cylinder").size()
        assert cyl_cnt >= 4, f"Cylindrical faces: expected >=4 (3 corner + 1 base hole), got {cyl_cnt}"
    
        # Volume sanity
        vol_upper = (base * tri_h / 2.0) * thickness
        vol = final.Volume()
        assert vol > 0, f"Volume: expected >0, got {vol}"
        assert vol < vol_upper, f"Volume: expected < {vol_upper} (triangle prism upper bound), got {vol}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00998356/gpt_generated.stl')
