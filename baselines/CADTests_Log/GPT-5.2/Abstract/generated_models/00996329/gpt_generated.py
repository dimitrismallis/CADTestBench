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
        outer_w = 40.0   # overall X size of the L profile
        outer_h = 30.0   # overall Y size of the L profile
        leg = 10.0       # thickness of each leg (so inner cutout is (outer_w-leg) x (outer_h-leg))
        thickness = 6.0  # extrusion thickness in Z
    
        TOL = 1e-3
    
        # --- Step 1: Create 2D L profile (outer rectangle minus inner rectangle) ---
        inner_w = outer_w - leg
        inner_h = outer_h - leg
        assert inner_w > 0 and inner_h > 0, "Inner rectangle must be positive; check outer and leg dimensions"
    
        # Make outer rect, then cut inner rect anchored to +X,+Y corner:
        # Outer: centered on origin. Inner: centered at (leg/2, leg/2) so its lower-left corner aligns to (leg, leg).
        profile = (
            cq.Workplane("XY")
            .rect(outer_w, outer_h)
            .rect(inner_w, inner_h)
            .translate((leg / 2.0, leg / 2.0, 0))  # move only the inner wire before extrusion? (applies to both pending wires in CQ)
        )
    
        # The translate above would move both wires if both are still pending.
        # So instead, build using explicit wire creation via two workplanes and then combine as face:
        outer_wp = cq.Workplane("XY").rect(outer_w, outer_h)
        inner_wp = cq.Workplane("XY").center(leg / 2.0, leg / 2.0).rect(inner_w, inner_h)
    
        # Create a face with a hole by extruding as a cut: extrude outer, then cut inner through same thickness later.
        # But we want to debug the 2D stage: we'll inspect wires on each workplane.
        # We'll treat Step 1 as "wires prepared", and do the boolean via extrusion+cut in Step 2.
    
        # --- Debug: Step 1 ---
        ow = outer_wp.wires().size()
        iw = inner_wp.wires().size()
        print(f"[Step 1 - 2D wires] Outer wire count: {ow} (expected: 1)")
        print(f"[Step 1 - 2D wires] Inner wire count: {iw} (expected: 1)")
        # For additional inspection, extrude each wire individually to check BBs without committing to final geometry yet.
        outer_test = cq.Workplane("XY").rect(outer_w, outer_h).extrude(1)
        inner_test = cq.Workplane("XY").center(leg/2.0, leg/2.0).rect(inner_w, inner_h).extrude(1)
        bb_o = outer_test.val().BoundingBox()
        bb_i = inner_test.val().BoundingBox()
        print(f"[Step 1 - 2D wires] Outer test BB (x,y,z): ({bb_o.xlen:.2f}, {bb_o.ylen:.2f}, {bb_o.zlen:.2f}) expected (~{outer_w:.2f}, ~{outer_h:.2f}, 1.00)")
        print(f"[Step 1 - 2D wires] Inner test BB (x,y,z): ({bb_i.xlen:.2f}, {bb_i.ylen:.2f}, {bb_i.zlen:.2f}) expected (~{inner_w:.2f}, ~{inner_h:.2f}, 1.00)")
        print(f"[Step 1 - 2D wires] {'PASS' if (ow==1 and iw==1 and abs(bb_o.xlen-outer_w)<0.01 and abs(bb_o.ylen-outer_h)<0.01 and abs(bb_i.xlen-inner_w)<0.01 and abs(bb_i.ylen-inner_h)<0.01) else 'MISMATCH: wire setup / dimensions wrong'}")
    
        # --- Step 2: Extrude to thickness and cut the inner void to form L ---
        result = (
            cq.Workplane("XY")
            .rect(outer_w, outer_h)
            .extrude(thickness)
            .faces(">Z").workplane()
            .center(leg / 2.0, leg / 2.0)
            .rect(inner_w, inner_h)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        faces = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
    
        expected_vol = (outer_w * outer_h - inner_w * inner_h) * thickness
        print(f"[Step 2 - Extrude+cut] BB (x,y,z): ({bb.xlen:.2f}, {bb.ylen:.2f}, {bb.zlen:.2f}) expected ({outer_w:.2f}, {outer_h:.2f}, {thickness:.2f})")
        print(f"[Step 2 - Extrude+cut] Volume: {vol:.2f} expected {expected_vol:.2f}")
        print(f"[Step 2 - Extrude+cut] Face count: {faces} (informational, expected >= 10 for L-prism)")
        print(f"[Step 2 - Extrude+cut] Cylindrical faces: {cyl_faces} expected 0")
        print(f"[Step 2 - Extrude+cut] {'PASS' if (abs(bb.xlen-outer_w)<0.01 and abs(bb.ylen-outer_h)<0.01 and abs(bb.zlen-thickness)<0.01 and abs(vol-expected_vol)/expected_vol < 0.02 and cyl_faces==0) else 'MISMATCH: final solid dimensions/volume unexpected'}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        assert abs(bb.xlen - outer_w) < 0.01, f"Overall X: expected {outer_w}, got {bb.xlen}"
        assert abs(bb.ylen - outer_h) < 0.01, f"Overall Y: expected {outer_h}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < 0.01, f"Overall Z: expected {thickness}, got {bb.zlen}"
    
        # Centering: outer box was centered at origin, so bounds should be symmetric in X and Y
        assert abs(bb.xmin + bb.xmax) < 0.01, f"X symmetry about origin: expected xmin=-xmax, got xmin={bb.xmin}, xmax={bb.xmax}"
        assert abs(bb.ymin + bb.ymax) < 0.01, f"Y symmetry about origin: expected ymin=-ymax, got ymin={bb.ymin}, ymax={bb.ymax}"
        # Extrusion from XY plane defaults to +Z from Z=0
        assert abs(bb.zmin - 0.0) < 0.01, f"Z min: expected 0.0 (extrude +Z), got {bb.zmin}"
        assert abs(bb.zmax - thickness) < 0.01, f"Z max: expected {thickness}, got {bb.zmax}"
    
        expected_vol = (outer_w * outer_h - inner_w * inner_h) * thickness
        assert abs(vol - expected_vol) / expected_vol < 0.02, f"Volume: expected ~{expected_vol:.2f}, got {vol:.2f}"
    
        # Top and bottom faces should be planar and exactly one each at extreme Z (each is an L-shaped face)
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
        assert result.faces("%Plane").size() >= 2, f"Planar face count: expected at least 2, got {result.faces('%Plane').size()}"
    
        # No cylindrical faces (no holes)
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Quick inside/outside sanity: point in removed corner should be outside; point in leg should be inside.
        shape = result.val()
        # Removed region is near (+X,+Y) quadrant inside inner cutout: choose point near top-right, mid-Z
        assert not shape.isInside((outer_w/2 - 1, outer_h/2 - 1, thickness/2)), "Point in cutout should be outside but is inside"
        # Kept region in vertical leg near left side: (-X, +Y) quadrant
        assert shape.isInside((-outer_w/2 + 1, outer_h/2 - 1, thickness/2)), "Point in leg should be inside but is outside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00996329/gpt_generated.stl')
