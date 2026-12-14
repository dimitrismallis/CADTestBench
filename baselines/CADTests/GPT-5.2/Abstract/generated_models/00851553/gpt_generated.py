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
        # -----------------------
        # Parameters (mm)
        # -----------------------
        W = 60.0                  # bench width (Y)
        L = 3.0 * W               # bench length (X) ~ 3x width
        D = W                     # bench depth/thickness (Z) equals width
    
        wall = 4.0                # wall thickness for hollow top
    
        leg_w = 16.0              # leg width (Y)
        leg_len = 3.0 * leg_w     # leg length (X) ~3x width
        leg_h = 3.0 * leg_w       # leg height (Z) ~3x width (vertical)
    
        # Position legs inset from ends a bit so they are clearly "left/right side"
        end_inset = 10.0
        leg_x_offset = (L / 2.0) - end_inset - (leg_len / 2.0)
    
        rod_d = leg_w - 2.0       # marginally less than leg width
        rod_z = -D / 2.0 - leg_h + rod_d * 0.7  # near bottom of legs
        rod_clearance = 1.0       # tiny inset so rod doesn't protrude past leg outer faces
        rod_len = 2.0 * leg_x_offset - leg_len - 2.0 * rod_clearance  # span between inner faces
    
        # -----------------------
        # Step 1: Upper bench top as extruded rectangle (box) and hollowed
        # -----------------------
        # Create box centered at origin. Z runs from -D/2 to +D/2.
        top = cq.Workplane("XY").box(L, W, D)
    
        # Hollow the inside by removing the top face and shelling inward
        top = top.faces(">Z").shell(-wall)
    
        # -----------------------
        # Step 2: Add two legs (rectangular prisms) attached to bottom of top
        # -----------------------
        leg = cq.Workplane("XY").box(leg_len, leg_w, leg_h)
    
        left_leg = leg.translate((-leg_x_offset, 0, -D / 2.0 - leg_h / 2.0))
        right_leg = leg.translate((leg_x_offset, 0, -D / 2.0 - leg_h / 2.0))
    
        result = top.union(left_leg).union(right_leg)
    
        # -----------------------
        # Step 3: Add cylindrical rod connecting bottoms of legs
        # -----------------------
        # Rod centered at origin in X/Y, aligned along X.
        rod = (
            cq.Workplane("YZ", origin=(0, 0, rod_z))
            .circle(rod_d / 2.0)
            .extrude(rod_len, both=True)
        )
        result = result.union(rod)
    
        # -----------------------
        # --- Final object verification ---
        # -----------------------
        TOL = 0.05
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions: X should be governed by top length L; Y by top width W; Z by legs
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        expected_z = D + leg_h  # top thickness plus leg height below
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z height: expected {expected_z}, got {bb.zlen}"
    
        # Centering: bench should be centered on origin in X and Y
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL, f"Center X: expected 0, got {cbb.x}"
        assert abs(cbb.y) < TOL, f"Center Y: expected 0, got {cbb.y}"
    
        # Top should be hollow: check that a point inside the top cavity is NOT inside solid
        # Choose a point well within cavity near top interior.
        cavity_pt = (0, 0, D / 2.0 - wall - 2.0)
        assert not solid.isInside(cavity_pt, tolerance=1e-6), f"Top cavity: expected point {cavity_pt} to be hollow (outside solid)"
    
        # But a point in the wall region should be inside
        wall_pt = (0, W / 2.0 - wall / 2.0, D / 2.0 - wall / 2.0)
        assert solid.isInside(wall_pt, tolerance=1e-6), f"Top wall: expected point {wall_pt} to be inside solid"
    
        # Legs presence: points inside each leg should be inside solid
        left_leg_pt = (-leg_x_offset, 0, -D / 2.0 - leg_h * 0.5)
        right_leg_pt = (leg_x_offset, 0, -D / 2.0 - leg_h * 0.5)
        assert solid.isInside(left_leg_pt, tolerance=1e-6), f"Left leg: expected point {left_leg_pt} inside solid"
        assert solid.isInside(right_leg_pt, tolerance=1e-6), f"Right leg: expected point {right_leg_pt} inside solid"
    
        # Rod presence: point at rod center should be inside
        rod_pt = (0, 0, rod_z)
        assert solid.isInside(rod_pt, tolerance=1e-6), f"Rod: expected point {rod_pt} inside solid"
    
        # Rod size check via circular edges count on rod end faces: at least 2 circular edges in model
        circ_edges = result.edges("%Circle").size()
        assert circ_edges >= 2, f"Circular edges: expected at least 2 (rod ends), got {circ_edges}"
    
        # Ensure there is at least one cylindrical face (the rod, plus possibly shell features if any)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected at least 1 (rod), got {cyl_faces}"
    
        # Volume check (approx): top outer box minus inner cavity plus legs plus rod.
        # Inner cavity dimensions after shell: (L-2w) x (W-2w) x (D-w) because top face removed.
        outer_top_vol = L * W * D
        inner_cavity_vol = max(L - 2 * wall, 0) * max(W - 2 * wall, 0) * max(D - wall, 0)
        top_expected = outer_top_vol - inner_cavity_vol
        legs_expected = 2.0 * (leg_len * leg_w * leg_h)
        rod_expected = math.pi * (rod_d / 2.0) ** 2 * (2.0 * rod_len)  # because extrude both=True gives total length 2*rod_len?
        # Correction: In CQ, extrude(distance, both=True) yields total length = distance*2.
        # We used extrude(rod_len, both=True), so total rod length is 2*rod_len.
        expected_vol = top_expected + legs_expected + rod_expected
    
        actual_vol = solid.Volume()
        # allow larger tolerance because shelling/boolean intersections may add/remove tiny volumes at overlaps
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.12, f"Volume: expected ~{expected_vol:.1f}, got {actual_vol:.1f} (rel err {rel_err:.3f})"
    
        # Single solid expected after unions
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00851553/gpt_generated.stl')
