import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        diameter = 0.374906
        height = 0.1875
    
        # Circle parameters
        cx = diameter / 2
        cy = diameter * 2 - 0.187124
        r = diameter / 2
    
        # Polygon points
        px0, py0 = 0.0, 0.0
        px1, py1 = 0.0, diameter
        px2 = diameter * 0.7 + 0.01883 - 0.0001
        py2 = diameter
    
        print(f"[Params] diameter={diameter}, height={height}")
        print(f"[Params] Circle center=({cx:.6f}, {cy:.6f}), radius={r:.6f}")
        print(f"[Params] Polygon pts: ({px0},{py0}), ({px1},{py1:.6f}), ({px2:.6f},{py2:.6f})")
    
        # --- Step 1: Build polygon face via Workplane wire ---
        # Create a closed triangular wire and convert to face
        poly_wire = (
            cq.Workplane("XY")
            .moveTo(px0, py0)
            .lineTo(px1, py1)
            .lineTo(px2, py2)
            .close()
            .val()  # get the Wire object
        )
    
        # --- Debug: Step 1 ---
        bb_pw = poly_wire.BoundingBox()
        print(f"[Step 1 - Poly Wire] BoundingBox: x=[{bb_pw.xmin:.4f},{bb_pw.xmax:.4f}], y=[{bb_pw.ymin:.4f},{bb_pw.ymax:.4f}]")
        print(f"[Step 1 - Poly Wire] xlen={bb_pw.xlen:.4f} (expected~{px2:.4f}), ylen={bb_pw.ylen:.4f} (expected~{diameter:.4f})")
    
        # --- Step 2: Build circle wire ---
        circle_wire = cq.Wire.makeCircle(r, cq.Vector(cx, cy, 0), cq.Vector(0, 0, 1))
    
        # --- Debug: Step 2 ---
        bb_cw = circle_wire.BoundingBox()
        print(f"[Step 2 - Circle Wire] BoundingBox: x=[{bb_cw.xmin:.4f},{bb_cw.xmax:.4f}], y=[{bb_cw.ymin:.4f},{bb_cw.ymax:.4f}]")
        print(f"[Step 2 - Circle Wire] xlen={bb_cw.xlen:.4f} (expected~{2*r:.4f}), ylen={bb_cw.ylen:.4f} (expected~{2*r:.4f})")
    
        # --- Step 3: Create faces from wires ---
        poly_face = cq.Face.makeFromWires(poly_wire)
        circle_face = cq.Face.makeFromWires(circle_wire)
    
        # --- Debug: Step 3 ---
        bb_pf = poly_face.BoundingBox()
        bb_cf = circle_face.BoundingBox()
        print(f"[Step 3 - Poly Face] BoundingBox: x=[{bb_pf.xmin:.4f},{bb_pf.xmax:.4f}], y=[{bb_pf.ymin:.4f},{bb_pf.ymax:.4f}]")
        print(f"[Step 3 - Circle Face] BoundingBox: x=[{bb_cf.xmin:.4f},{bb_cf.xmax:.4f}], y=[{bb_cf.ymin:.4f},{bb_cf.ymax:.4f}]")
        print(f"[Step 3 - Poly Face] Area={poly_face.Area():.6f}")
        print(f"[Step 3 - Circle Face] Area={circle_face.Area():.6f} (expected~{math.pi*r*r:.6f})")
    
        # --- Step 4: Extrude each face using Shell + Solid approach ---
        # Use cq.Shell and cq.Solid via the correct API
        # Build extrusion vector
        extrude_vec = cq.Vector(0, 0, height)
    
        # Use cq.Workplane to extrude each face by adding as pending wire and extruding
        # Approach: use the wire directly in a Workplane and extrude
        poly_solid_wp = cq.Workplane("XY").add(poly_wire).toPending().extrude(height)
        circle_solid_wp = cq.Workplane("XY").add(circle_wire).toPending().extrude(height)
    
        # --- Debug: Step 4 ---
        bb_ps = poly_solid_wp.val().BoundingBox()
        bb_cs = circle_solid_wp.val().BoundingBox()
        print(f"[Step 4 - Poly Solid] BoundingBox: x=[{bb_ps.xmin:.4f},{bb_ps.xmax:.4f}], y=[{bb_ps.ymin:.4f},{bb_ps.ymax:.4f}], z=[{bb_ps.zmin:.4f},{bb_ps.zmax:.4f}]")
        print(f"[Step 4 - Circle Solid] BoundingBox: x=[{bb_cs.xmin:.4f},{bb_cs.xmax:.4f}], y=[{bb_cs.ymin:.4f},{bb_cs.ymax:.4f}], z=[{bb_cs.zmin:.4f},{bb_cs.zmax:.4f}]")
        print(f"[Step 4 - Poly Solid] Volume={poly_solid_wp.val().Volume():.6f}")
        print(f"[Step 4 - Circle Solid] Volume={circle_solid_wp.val().Volume():.6f} (expected~{math.pi*r*r*height:.6f})")
    
        # --- Step 5: Union the two solids ---
        combined_wp = poly_solid_wp.union(circle_solid_wp)
    
        # --- Debug: Step 5 ---
        bb_comb = combined_wp.val().BoundingBox()
        print(f"[Step 5 - Combined] BoundingBox: x=[{bb_comb.xmin:.4f},{bb_comb.xmax:.4f}], y=[{bb_comb.ymin:.4f},{bb_comb.ymax:.4f}], z=[{bb_comb.zmin:.4f},{bb_comb.zmax:.4f}]")
        print(f"[Step 5 - Combined] Volume={combined_wp.val().Volume():.6f}")
        poly_vol = poly_solid_wp.val().Volume()
        circle_vol = circle_solid_wp.val().Volume()
        print(f"[Step 5 - Combined] poly_vol={poly_vol:.6f}, circle_vol={circle_vol:.6f}, sum={poly_vol+circle_vol:.6f}")
        print(f"[Step 5 - Combined] {'PASS' if combined_wp.val().Volume() <= poly_vol + circle_vol + 0.001 else 'MISMATCH: volume too large'}")
    
        # --- Step 6: Translate to center vertically (shift by -height/2 in Z) ---
        result = combined_wp.translate((0, 0, -height / 2))
    
        # --- Debug: Step 6 ---
        bb_final = result.val().BoundingBox()
        z_center = (bb_final.zmin + bb_final.zmax) / 2
        print(f"[Step 6 - Centered] BoundingBox: x=[{bb_final.xmin:.4f},{bb_final.xmax:.4f}], y=[{bb_final.ymin:.4f},{bb_final.ymax:.4f}], z=[{bb_final.zmin:.4f},{bb_final.zmax:.4f}]")
        print(f"[Step 6 - Centered] zlen={bb_final.zlen:.4f} (expected {height:.4f})")
        print(f"[Step 6 - Centered] z_center={z_center:.6f} (expected 0.0)")
        print(f"[Step 6 - Centered] Volume={result.val().Volume():.6f}")
        print(f"[Step 6 - Centered] {'PASS' if abs(z_center) < 0.001 and abs(bb_final.zlen - height) < 0.001 else 'MISMATCH: centering or height wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Height check
        assert abs(bb.zlen - height) < TOL, f"Z height: expected {height:.4f}, got {bb.zlen:.4f}"
    
        # Vertical centering check
        z_ctr = (bb.zmin + bb.zmax) / 2
        assert abs(z_ctr) < TOL, f"Z center: expected 0.0, got {z_ctr:.6f}"
    
        # Volume positive
        assert vol > 0, f"Volume should be positive, got {vol}"
    
        # Volume should be <= sum of parts (union removes overlap)
        assert vol <= poly_vol + circle_vol + TOL, \
            f"Combined volume {vol:.6f} should be <= sum {poly_vol + circle_vol:.6f}"
    
        # Volume should be >= largest single component
        assert vol >= max(poly_vol, circle_vol) - TOL, \
            f"Combined volume {vol:.6f} should be >= max component {max(poly_vol, circle_vol):.6f}"
    
        # X extent: should reach from near 0 to ~diameter (circle right edge = cx + r = diameter)
        assert bb.xmin <= TOL, f"X min should be near 0, got {bb.xmin:.4f}"
        assert abs(bb.xmax - diameter) < TOL, \
            f"X max should be ~{diameter:.4f} (cx+r), got {bb.xmax:.4f}"
    
        # Y extent: should start at 0 (polygon bottom) and reach cy+r (circle top)
        expected_ymax = cy + r
        assert bb.ymin <= TOL, f"Y min should be near 0, got {bb.ymin:.4f}"
        assert abs(bb.ymax - expected_ymax) < TOL, \
            f"Y max should be ~{expected_ymax:.4f}, got {bb.ymax:.4f}"
    
        print(f"[Final] All assertions passed! vol={vol:.6f}, bbox=({bb.xlen:.4f},{bb.ylen:.4f},{bb.zlen:.4f})")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00857821/gpt_generated.stl')
