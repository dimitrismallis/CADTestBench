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
        W = 80.0          # rectangle length (X) and triangle base length
        H = 40.0          # rectangle height (Y)
        T = 25.0          # triangle height (adds on top of rectangle)
        cut = 10.0        # size of corner cutouts (legs of right triangles)
        th = 4.0          # extrusion thickness (Z)
    
        TOL = 1e-3
    
        # --- Step 1: Sketch a rectangle (as a face) ---
        # Rectangle centered on origin: x in [-W/2, W/2], y in [-H/2, H/2]
        rect_face = cq.Workplane("XY").rect(W, H).extrude(0.1)  # make a thin solid just to inspect quickly
        # We'll rebuild as a 2D face next step; this is a debug-friendly "sketch proxy".
    
        # --- Debug: Step 1 ---
        bb = rect_face.val().BoundingBox()
        print(f"[Step 1 - Rectangle proxy solid] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected approx=({W:.2f},{H:.2f},0.10)")
        print(f"[Step 1 - Rectangle proxy solid] Volume={rect_face.val().Volume():.2f} expected~{W*H*0.1:.2f}")
        print(f"[Step 1 - Rectangle proxy solid] Faces={rect_face.faces().size()} (expected 6 for a thin box-like solid)")
        ok = abs(bb.xlen - W) < 1e-6 and abs(bb.ylen - H) < 1e-6
        print(f"[Step 1 - Rectangle proxy solid] {'PASS' if ok else 'MISMATCH: rectangle dimensions not as expected'}")
    
        # --- Step 2: Create the "house" pentagon outline (rectangle + top isosceles triangle) as a 2D wire/face ---
        # Pentagon vertices (clockwise):
        # bottom-left, bottom-right, top-right(rect), apex, top-left(rect)
        bl = (-W/2, -H/2)
        br = ( W/2, -H/2)
        tr = ( W/2,  H/2)
        apex = (0.0,  H/2 + T)
        tl = (-W/2,  H/2)
    
        house_face = (
            cq.Workplane("XY")
            .moveTo(*bl)
            .lineTo(*br)
            .lineTo(*tr)
            .lineTo(*apex)
            .lineTo(*tl)
            .close()
            .extrude(0.1)  # again a thin proxy to inspect area/bbox
        )
    
        # --- Debug: Step 2 ---
        bb = house_face.val().BoundingBox()
        expected_x = W
        expected_y = H + T
        print(f"[Step 2 - House proxy solid] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected approx=({expected_x:.2f},{expected_y:.2f},0.10)")
        print(f"[Step 2 - House proxy solid] Volume={house_face.val().Volume():.2f}")
        print(f"[Step 2 - House proxy solid] Faces={house_face.faces().size()} (thin extrusion -> typically 7 faces for a 5-edge prism)")
        ok = abs(bb.xlen - expected_x) < 1e-6 and abs(bb.ylen - expected_y) < 1e-6
        print(f"[Step 2 - House proxy solid] {'PASS' if ok else 'MISMATCH: house bbox not as expected'}")
    
        # --- Step 3: Cut out bottom-left and bottom-right corners (2D cuts) ---
        # We'll perform these cuts on a true 2D face via extrude-cut on a thin proxy, then later rebuild/extrude to final thickness.
        # Define two triangular cut profiles:
        # Left cut triangle vertices: (-W/2,-H/2), (-W/2+cut,-H/2), (-W/2,-H/2+cut)
        # Right cut triangle vertices: (W/2,-H/2), (W/2-cut,-H/2), (W/2,-H/2+cut)
        proxy = (
            cq.Workplane("XY")
            .moveTo(*bl)
            .lineTo(*br)
            .lineTo(*tr)
            .lineTo(*apex)
            .lineTo(*tl)
            .close()
            .extrude(0.1)
        )
    
        # Cut left corner
        proxy = (
            proxy.faces(">Z").workplane(centerOption="CenterOfMass")
            .moveTo(-W/2, -H/2)
            .lineTo(-W/2 + cut, -H/2)
            .lineTo(-W/2, -H/2 + cut)
            .close()
            .cutThruAll()
        )
    
        # Cut right corner
        proxy = (
            proxy.faces(">Z").workplane(centerOption="CenterOfMass")
            .moveTo(W/2, -H/2)
            .lineTo(W/2 - cut, -H/2)
            .lineTo(W/2, -H/2 + cut)
            .close()
            .cutThruAll()
        )
    
        # --- Debug: Step 3 ---
        bb = proxy.val().BoundingBox()
        print(f"[Step 3 - Corner-cut proxy solid] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected approx=({W:.2f},{H+T:.2f},0.10)")
        print(f"[Step 3 - Corner-cut proxy solid] Volume={proxy.val().Volume():.2f}")
        print(f"[Step 3 - Corner-cut proxy solid] Faces={proxy.faces().size()}")
        # Expect at least two additional vertical faces from the cutouts
        ok = abs(bb.xlen - W) < 1e-6 and abs(bb.ylen - (H + T)) < 1e-6
        print(f"[Step 3 - Corner-cut proxy solid] {'PASS' if ok else 'MISMATCH: bbox changed unexpectedly after corner cuts'}")
    
        # --- Step 4: Extrude the final sketch by thickness th ---
        # Rebuild the profile as a single wire, then apply corner cuts as "mode='s'" (subtract) using a Sketch,
        # and extrude once to the desired thickness.
        s = (
            cq.Sketch()
            .polygon([bl, br, tr, apex, tl])  # main pentagon "house"
            # subtract bottom-left corner triangle
            .polygon([(-W/2, -H/2), (-W/2 + cut, -H/2), (-W/2, -H/2 + cut)], mode="s")
            # subtract bottom-right corner triangle
            .polygon([(W/2, -H/2), (W/2 - cut, -H/2), (W/2, -H/2 + cut)], mode="s")
        )
    
        result = cq.Workplane("XY").placeSketch(s).extrude(th)
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        print(f"[Step 4 - Final extrude] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected=({W:.2f},{H+T:.2f},{th:.2f})")
        print(f"[Step 4 - Final extrude] Volume={result.val().Volume():.2f}")
        print(f"[Step 4 - Final extrude] Faces={result.faces().size()} Edges={result.edges().size()}")
        print(f"[Step 4 - Final extrude] Planar faces={result.faces('%Plane').size()} (should be all faces for a prismatic extrude)")
        ok = abs(bb.xlen - W) < 1e-6 and abs(bb.ylen - (H + T)) < 1e-6 and abs(bb.zlen - th) < 1e-6
        print(f"[Step 4 - Final extrude] {'PASS' if ok else 'MISMATCH: final dimensions not as expected'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - W) < 1e-6, f"Overall X length: expected {W}, got {bb.xlen}"
        assert abs(bb.ylen - (H + T)) < 1e-6, f"Overall Y length: expected {H+T}, got {bb.ylen}"
        assert abs(bb.zlen - th) < 1e-6, f"Overall Z thickness: expected {th}, got {bb.zlen}"
    
        # Should be centered in X and roughly centered in Y around 0 for the rectangle portion,
        # but apex extends further +Y; bounding box center should still be near y=(T/2)?? Actually:
        # ymin=-H/2, ymax=H/2+T => center y = (T)/2
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < 1e-6, f"BB center X: expected 0, got {cbb.x}"
        assert abs(cbb.y - (T/2)) < 1e-6, f"BB center Y: expected {T/2}, got {cbb.y}"
        assert abs(cbb.z - (th/2)) < 1e-6, f"BB center Z: expected {th/2}, got {cbb.z}"
    
        # Volume check: volume = thickness * area(profile)
        # Area(profile) = rect + triangle - 2*(cut^2/2)
        area_expected = (W * H) + (0.5 * W * T) - (2.0 * (0.5 * cut * cut))
        vol_expected = area_expected * th
        vol_actual = solid.Volume()
        rel_err = abs(vol_actual - vol_expected) / vol_expected
        assert rel_err < 0.02, f"Volume: expected ~{vol_expected:.2f}, got {vol_actual:.2f} (rel err {rel_err:.3f})"
    
        # Face type sanity: extruded planar polygon should have only planar faces
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Face types: expected all planar faces, planar={result.faces('%Plane').size()} total={result.faces().size()}"
        )
    
        # Top and bottom faces exist and are planar
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # There should be exactly 1 solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00997616/gpt_generated.stl')
