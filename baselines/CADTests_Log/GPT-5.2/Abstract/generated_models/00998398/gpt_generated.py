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
        TOL = 1e-3
    
        # --- Parameters / 2D definition ---
        # Irregular pentagon, defined CCW. Bottom edge is horizontal between p0 and p1 and is the shortest edge.
        p0 = (-10.0, 0.0)
        p1 = (-4.0, 0.0)     # bottom edge length = 6 (intended shortest)
        p2 = (2.5, 6.0)
        p3 = (-1.0, 16.0)
        p4 = (-13.0, 9.0)
        pts = [p0, p1, p2, p3, p4]
    
        def edge_lengths(poly_pts):
            L = []
            for i in range(len(poly_pts)):
                x1, y1 = poly_pts[i]
                x2, y2 = poly_pts[(i + 1) % len(poly_pts)]
                L.append(math.hypot(x2 - x1, y2 - y1))
            return L
    
        lens = edge_lengths(pts)
        bottom_len = lens[0]
        min_len = min(lens)
        pent_height = max(y for _, y in pts) - min(y for _, y in pts)
        extrude_h = 1.9 * pent_height  # "almost" 2x pentagon height
    
        # --- Step 1: Create closed wire and face (for debug) ---
        profile_wp = cq.Workplane("XY").polyline(pts).close()
        wire = profile_wp.wire().val()  # single closed wire
        face = cq.Face.makeFromWires(wire)
        sketch = cq.Workplane("XY").add(face)
    
        # --- Debug: Step 1 ---
        bb = face.BoundingBox()
        print("[Step 1 - Pentagon sketch] Points:", pts)
        print(f"[Step 1 - Pentagon sketch] Edge lengths: {[round(x,3) for x in lens]}")
        print(f"[Step 1 - Pentagon sketch] Bottom edge length: {bottom_len:.3f} (expected shortest)")
        print(f"[Step 1 - Pentagon sketch] Min edge length overall: {min_len:.3f}")
        print(f"[Step 1 - Pentagon sketch] Pentagon height (Y span): {pent_height:.3f}")
        print(f"[Step 1 - Pentagon sketch] Face BoundingBox: xlen={bb.xlen:.3f}, ylen={bb.ylen:.3f}, zlen={bb.zlen:.6f} (expected zlen ~ 0)")
        print(f"[Step 1 - Pentagon sketch] Face area: {face.Area():.3f} (expected > 0)")
        print(f"[Step 1 - Pentagon sketch] Face count (via sketch.faces()): {sketch.faces().size()} (expected: 1)")
        print("[Step 1 - Pentagon sketch] " +
              ("PASS" if (abs(bb.zlen) < 1e-6 and face.Area() > 1e-6 and abs(bottom_len - min_len) < 1e-6)
               else "MISMATCH: nonplanar/zero-area or bottom edge not shortest"))
    
        # --- Step 2: Extrude into pentagonal prism ---
        result = cq.Workplane("XY").polyline(pts).close().extrude(extrude_h)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb2 = solid.BoundingBox()
        vol = solid.Volume()
        total_faces = result.faces().size()
        plane_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Extrude] Extrude height target: {extrude_h:.3f} (expected ~1.9 * {pent_height:.3f})")
        print(f"[Step 2 - Extrude] Solid BoundingBox: xlen={bb2.xlen:.3f}, ylen={bb2.ylen:.3f}, zlen={bb2.zlen:.3f} (expected zlen ~ {extrude_h:.3f})")
        print(f"[Step 2 - Extrude] Volume: {vol:.3f} (expected > 0)")
        print(f"[Step 2 - Extrude] Face counts: total={total_faces}, planar={plane_faces}, cylindrical={cyl_faces} (expected: 7 total, 7 planar, 0 cylindrical)")
        print("[Step 2 - Extrude] " +
              ("PASS" if (abs(bb2.zlen - extrude_h) < 1e-3 and vol > 1e-6 and total_faces == 7 and plane_faces == 7 and cyl_faces == 0)
               else "MISMATCH: extrusion height/volume/face counts unexpected"))
    
        # --- Final object verification ---
        final_solid = result.val()
        bbF = final_solid.BoundingBox()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert abs(bbF.zlen - extrude_h) < 1e-3, f"Extrusion height: expected {extrude_h}, got {bbF.zlen}"
        assert final_solid.Volume() > 1e-6, f"Volume expected > 0, got {final_solid.Volume()}"
    
        assert result.faces().size() == 7, f"Face count: expected 7 (5 sides + top + bottom), got {result.faces().size()}"
        assert result.faces("%Plane").size() == 7, f"Planar face count: expected 7, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical face count: expected 0, got {result.faces('%Cylinder').size()}"
    
        lens_final = edge_lengths(pts)
        assert abs(lens_final[0] - min(lens_final)) < 1e-9, (
            f"Bottom edge not shortest: bottom={lens_final[0]}, min={min(lens_final)}, all={lens_final}"
        )
    
        ratio = extrude_h / pent_height if pent_height > 0 else 0.0
        assert 1.7 <= ratio <= 2.0, f"Extrude/height ratio: expected ~2 (1.7..2.0), got {ratio}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00998398/gpt_generated.stl')
