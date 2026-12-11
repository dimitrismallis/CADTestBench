import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    
    def _bb_str(bb):
        return f"xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f} (xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}, ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}, zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f})"
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as provided) ---
        pts = [(0.6147, 0.0), (1.500795, 0.0), (0.886095, 0.354438), (0.0, 0.354438)]
        height = 0.425326
        hole_w = 0.306589
        hole_h = 0.25874
    
        # For a parallelogram, centroid == average of vertices
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
    
        # --- Step 1: Parallelogram sketch + extrude ---
        base = (
            cq.Workplane("XY")
            .moveTo(*pts[0])
            .lineTo(*pts[1])
            .lineTo(*pts[2])
            .lineTo(*pts[3])
            .close()
            .extrude(height)
        )
    
        # --- Debug: Step 1 ---
        s1 = base.val()
        bb1 = s1.BoundingBox()
        print("[Step 1 - Extruded parallelogram] BB:", _bb_str(bb1))
        print(f"[Step 1 - Extruded parallelogram] Expected zlen={height:.6f}")
        print(f"[Step 1 - Extruded parallelogram] Volume={s1.Volume():.9f}")
        print(f"[Step 1 - Extruded parallelogram] Faces={base.faces().size()} (expected: 6 for a simple prism)")
        print(
            "[Step 1 - Extruded parallelogram] "
            + ("PASS" if abs(bb1.zlen - height) < 1e-6 and base.faces().size() == 6 else "MISMATCH")
        )
    
        # --- Step 2: Hole profile on top face, centered at parallelogram centroid ---
        hole_profile_wp = (
            base.faces(">Z")
            .workplane(centerOption="ProjectedOrigin")
            .center(cx, cy)
            .rect(hole_w, hole_h)
        )
    
        # --- Debug: Step 2 ---
        s2 = base.val()
        bb2 = s2.BoundingBox()
        print("[Step 2 - Hole profile sketched] Solid unchanged BB:", _bb_str(bb2))
        print(
            f"[Step 2 - Hole profile sketched] Hole rectangle w={hole_w:.6f}, h={hole_h:.6f}, centered at (cx,cy)=({cx:.6f},{cy:.6f})"
        )
        print(f"[Step 2 - Hole profile sketched] Volume (unchanged)={s2.Volume():.9f}")
        print("[Step 2 - Hole profile sketched] PASS" if abs(bb2.zlen - height) < 1e-6 else "[Step 2 - Hole profile sketched] MISMATCH")
    
        # --- Step 3: Cut through all to create a through-hole ---
        result = hole_profile_wp.cutThruAll()
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        print("[Step 3 - Through-hole cut] BB:", _bb_str(bb3))
        print(f"[Step 3 - Through-hole cut] Expected zlen={height:.6f} (same as base)")
        print(f"[Step 3 - Through-hole cut] Volume={s3.Volume():.9f}")
        print(f"[Step 3 - Through-hole cut] Faces={result.faces().size()} (expected: >6 due to interior hole faces)")
        print(f"[Step 3 - Through-hole cut] Cylindrical faces={result.faces('%Cylinder').size()} (expected: 0)")
        print(
            "[Step 3 - Through-hole cut] "
            + ("PASS" if abs(bb3.zlen - height) < 1e-6 and result.faces().size() > 6 else "MISMATCH")
        )
    
        # --- Final object verification ---
        TOL = 1e-6
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall height preserved
        assert abs(bb.zlen - height) < TOL, f"Overall height: expected {height}, got {bb.zlen}"
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Must remove material
        base_vol = base.val().Volume()
        final_vol = final.Volume()
        assert final_vol < base_vol, f"Volume reduction: expected final < base. base={base_vol}, final={final_vol}"
    
        # Hole should create additional faces (inner walls)
        face_cnt = result.faces().size()
        assert face_cnt > 6, f"Face count: expected >6 after through-hole, got {face_cnt}"
    
        # Through-hole check: a point at hole center mid-height must be outside solid
        mid_z = (bb.zmin + bb.zmax) / 2.0
        hole_center_pt = (cx, cy, mid_z)
        assert not final.isInside(hole_center_pt, tolerance=1e-7), (
            f"Hole clearance: expected point {hole_center_pt} to be outside solid (in void), but it is inside"
        )
    
        # Material presence check:
        # Choose a point that is definitely outside the hole footprint (shift in +X direction),
        # but still within the parallelogram's bounding box and (empirically) within the prism.
        # We compute a safe shift limited by available space to xmax.
        max_shift_x = (bb.xmax - cx) - 0.02 * bb.xlen  # keep a small margin from the edge
        needed_shift_x = (hole_w / 2.0) + 0.02 * bb.xlen
        shift_x = min(max_shift_x, needed_shift_x)
        material_pt = (cx + shift_x, cy, mid_z)
    
        # Debug print for chosen material probe point (still final verification block, but print is ok)
        print(f"[Final verification] Probing material_pt={material_pt}, hole_center_pt={hole_center_pt}, shift_x={shift_x:.6f}")
    
        assert final.isInside(material_pt, tolerance=1e-7), (
            f"Material presence: expected point {material_pt} to be inside solid, but it is not"
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00039365/gpt_generated.stl')
