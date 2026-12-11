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
        # --- Parameters (units as given) ---
        L1 = 1.40217
        W1 = 0.062517
        H1 = 0.75
    
        L2 = 1.27174
        W2 = 0.103421
        H2 = 0.75
    
        trap_base_w = 1.33696
        trap_top_w = 1.30              # slightly smaller than base
        trap_side_angle_deg = 72.0
        H3 = 0.75
    
        dx = (trap_base_w - trap_top_w) / 2.0
        trap_sketch_h = dx * math.tan(math.radians(trap_side_angle_deg))
    
        # --- Step 1: Bottom rectangular prism (centered about origin) ---
        result = cq.Workplane("XY").box(L1, W1, H1, centered=True)
    
        # --- Step 2: Middle rectangular prism on top ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(L2, W2)
            .extrude(H2)
        )
    
        # --- Step 3: Top isosceles trapezoid prism on top of middle ---
        yb = -trap_sketch_h / 2.0
        yt = +trap_sketch_h / 2.0
        xb = trap_base_w / 2.0
        xt = trap_top_w / 2.0
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .moveTo(-xb, yb)
            .lineTo(xb, yb)
            .lineTo(xt, yt)
            .lineTo(-xt, yt)
            .close()
            .extrude(H3)
        )
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        exp_x = max(L1, trap_base_w)
        exp_y = max(W1, W2, trap_sketch_h)
        exp_zlen = H1 + H2 + H3
    
        assert result.solids().size() == 1, f"Solids: expected 1 solid, got {result.solids().size()}"
    
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_zlen) < TOL, f"Overall Z length: expected {exp_zlen}, got {bb.zlen}"
    
        exp_zmin = -H1 / 2.0
        exp_zmax = H1 / 2.0 + H2 + H3
        assert abs(bb.zmin - exp_zmin) < TOL, f"Z min: expected {exp_zmin}, got {bb.zmin}"
        assert abs(bb.zmax - exp_zmax) < TOL, f"Z max: expected {exp_zmax}, got {bb.zmax}"
    
        cbb = solid.CenterOfBoundBox()
        exp_cz = 0.5 * (exp_zmin + exp_zmax)
        assert abs(cbb.x) < TOL, f"BBox center X: expected ~0, got {cbb.x}"
        assert abs(cbb.y) < TOL, f"BBox center Y: expected ~0, got {cbb.y}"
        assert abs(cbb.z - exp_cz) < TOL, f"BBox center Z: expected ~{exp_cz}, got {cbb.z}"
    
        # Volume
        v1 = L1 * W1 * H1
        v2 = L2 * W2 * H2
        a_trap = (trap_base_w + trap_top_w) * 0.5 * trap_sketch_h
        v3 = a_trap * H3
        v_exp = v1 + v2 + v3
        v_act = solid.Volume()
        assert abs(v_act - v_exp) / v_exp < 1e-3, f"Volume: expected {v_exp}, got {v_act}"
    
        # Face-type sanity: should be entirely planar (no fillets/holes)
        all_faces = result.faces().size()
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == all_faces, f"Face types: expected all planar, planar={plane_faces}, total={all_faces}"
    
        # There should be exactly one outermost bottom and one outermost top face
        assert result.faces("<Z").size() == 1, f"Bottom faces at min Z: expected 1, got {result.faces('<Z').size()}"
        assert result.faces(">Z").size() == 1, f"Top faces at max Z: expected 1, got {result.faces('>Z').size()}"
    
        # There must be multiple horizontal faces (|Z): bottom, top, and step/ledge faces
        horiz_faces = result.faces("|Z").size()
        assert horiz_faces >= 4, f"Horizontal faces (|Z): expected >= 4, got {horiz_faces}"
    
        # There must be vertical side faces (#Z)
        vert_faces = result.faces("#Z").size()
        assert vert_faces >= 8, f"Vertical faces (#Z): expected >= 8, got {vert_faces}"
    
        # COM symmetry in X,Y; Z within bounds
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"COM X: expected ~0, got {com.x}"
        assert abs(com.y) < TOL, f"COM Y: expected ~0, got {com.y}"
        assert (bb.zmin - TOL) <= com.z <= (bb.zmax + TOL), f"COM Z: expected within [{bb.zmin}, {bb.zmax}], got {com.z}"
    
        # Containment spot-checks
        assert solid.isInside((0, 0, 0), tolerance=1e-6), "Containment: expected origin inside bottom block"
        assert solid.isInside((0, 0, H1 / 2.0 + 0.1), tolerance=1e-6), "Containment: expected point inside middle block"
        assert solid.isInside((0, 0, H1 / 2.0 + H2 + 0.1), tolerance=1e-6), "Containment: expected point inside trapezoid prism"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00009843/gpt_generated.stl')
