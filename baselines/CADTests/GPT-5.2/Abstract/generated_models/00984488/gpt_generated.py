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
        # --- Parameters ---
        square_side = 40.0     # mm
        extrude_h = 10.0       # mm
        r = square_side / 2.0  # semicircle radius so diameter equals square top width
    
        # --- Step 1: Sketch a square (as a rectangle) ---
        # Place square centered on origin, so its top edge is at y=+square_side/2
        # (Using rect(w,h) yields a closed wire suitable for extrusion.)
        wp = cq.Workplane("XY").rect(square_side, square_side)
    
        # --- Step 2: Attach a semicircle to the top edge of the square ---
        # Build a closed profile by explicitly tracing the *outer boundary*:
        # Start at bottom-left corner of square, go around square, then follow a top semicircle.
        #
        # Outer boundary points:
        # bottom-left  = (-r, -r)
        # bottom-right = (+r, -r)
        # top-right    = (+r, +r)
        # top-left     = (-r, +r)
        #
        # Semicircle: from top-right to top-left with center at (0, +r) and radius r,
        # bulging upward. Use a 3-point arc with midpoint at (0, +r + r) = (0, +2r).
        profile = (
            cq.Workplane("XY")
            .moveTo(-r, -r)
            .lineTo(r, -r)
            .lineTo(r, r)
            .threePointArc((0.0, 2.0 * r), (-r, r))
            .close()
        )
    
        # --- Step 3: Extrude entire sketch ---
        result = profile.extrude(extrude_h)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions:
        # X: width should be square_side
        # Y: square spans [-r, +r], semicircle adds up to y=+2r, so total ylen = 3r = 1.5*square_side
        # Z: extrude height
        exp_x = square_side
        exp_y = 3.0 * r
        exp_z = extrude_h
        assert abs(bb.xlen - exp_x) < TOL, f"BoundingBox X len: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"BoundingBox Y len: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"BoundingBox Z len: expected {exp_z}, got {bb.zlen}"
    
        # Position checks (centered in X, and min/max Y as expected)
        assert abs((bb.xmin + bb.xmax) / 2.0 - 0.0) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs(bb.ymin - (-r)) < TOL, f"Y min: expected {-r}, got {bb.ymin}"
        assert abs(bb.ymax - (2.0 * r)) < TOL, f"Y max: expected {2.0*r}, got {bb.ymax}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_h) < TOL, f"Z max: expected {extrude_h}, got {bb.zmax}"
    
        # Volume check:
        # Area = square_area + semicircle_area = s^2 + (1/2)*pi*r^2, with r=s/2
        exp_area = square_side * square_side + 0.5 * math.pi * (r ** 2)
        exp_vol = exp_area * extrude_h
        got_vol = solid.Volume()
        assert abs(got_vol - exp_vol) / exp_vol < 1e-3, f"Volume: expected {exp_vol}, got {got_vol}"
    
        # Face type checks:
        # Extrusion of a planar profile should have:
        # - 2 planar faces in XY (top and bottom)
        # - additional planar side faces (from straight segments)
        # - exactly 1 cylindrical side face (from the semicircle arc)
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (from semicircle), got {cyl_faces}"
    
        top_faces = result.faces(">Z").size()
        bot_faces = result.faces("<Z").size()
        assert top_faces == 1, f"Top faces at >Z: expected 1, got {top_faces}"
        assert bot_faces == 1, f"Bottom faces at <Z: expected 1, got {bot_faces}"
    
        # Ensure single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00984488/gpt_generated.stl')
