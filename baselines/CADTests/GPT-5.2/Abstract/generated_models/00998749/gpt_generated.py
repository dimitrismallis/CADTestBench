import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        base_h = 50.0            # Y size
        base_w = 2.0 * base_h    # X size (twice height)
        base_t = 3.0             # base thickness
    
        wall_t = 3.0             # wall thickness
        wall_h = 30.0            # wall height
        inner_fillet_r = 1.0     # fillet radius for inside vertical corners
    
        assert wall_t * 2 < base_h and wall_t * 2 < base_w
    
        inner_w = base_w - 2.0 * wall_t
        inner_h = base_h - 2.0 * wall_t
    
        # --- Step 1: Base plate ---
        result = cq.Workplane("XY").rect(base_w, base_h).extrude(base_t)
    
        # --- Step 2: Wall ring extruded upward from top of base ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(base_w, base_h)
            .rect(inner_w, inner_h)
            .extrude(wall_h)
        )
    
        # --- Step 3: Fillet the inside vertical edges at the four inner corners ---
        corner_pts = [
            ( inner_w/2.0,  inner_h/2.0),
            ( inner_w/2.0, -inner_h/2.0),
            (-inner_w/2.0,  inner_h/2.0),
            (-inner_w/2.0, -inner_h/2.0),
        ]
    
        all_vert_edges = result.edges("|Z").vals()
    
        def dist2_xy(edge, px, py):
            cc = edge.CenterOfBoundBox()
            return (cc.x - px) ** 2 + (cc.y - py) ** 2
    
        chosen_edges = []
        used = set()
        for (px, py) in corner_pts:
            best = None
            best_d2 = 1e99
            for e in all_vert_edges:
                key = id(e.wrapped) if hasattr(e, "wrapped") else id(e)
                if key in used:
                    continue
                d2 = dist2_xy(e, px, py)
                if d2 < best_d2:
                    best_d2 = d2
                    best = e
            assert best is not None
            chosen_edges.append(best)
            used.add(id(best.wrapped) if hasattr(best, "wrapped") else id(best))
    
        result = result.edges("|Z").filter(lambda e: any(e.isSame(ce) for ce in chosen_edges)).fillet(inner_fillet_r)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        exp_x = base_w
        exp_y = base_h
        exp_z = base_t + wall_h
    
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z: expected {exp_z}, got {bb.zlen}"
    
        # Centering/symmetry:
        # - Bounding-box center should be at origin in X/Y and at mid-height in Z
        bc = solid.CenterOfBoundBox()
        assert abs(bc.x) < TOL, f"BBox center X: expected ~0, got {bc.x}"
        assert abs(bc.y) < TOL, f"BBox center Y: expected ~0, got {bc.y}"
        assert abs(bc.z - exp_z / 2.0) < TOL, f"BBox center Z: expected {exp_z/2.0}, got {bc.z}"
    
        # - Center of mass should be centered in X/Y, but Z should be below mid-height for open box
        com = solid.Center()
        assert abs(com.x) < TOL, f"COM X: expected ~0, got {com.x}"
        assert abs(com.y) < TOL, f"COM Y: expected ~0, got {com.y}"
        assert (base_t / 2.0) < com.z < (exp_z / 2.0), (
            f"COM Z: expected between {base_t/2.0} and {exp_z/2.0} for open box, got {com.z}"
        )
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Planar top/bottom faces
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # Cylindrical faces from fillets
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 4, f"Cylindrical faces from inner fillets: expected >=4, got {cyl_faces}"
    
        # Volume (nominal, ignoring small fillet material change)
        base_vol = base_w * base_h * base_t
        outer_area = base_w * base_h
        inner_area = inner_w * inner_h
        wall_ring_area = outer_area - inner_area
        wall_vol_nominal = wall_ring_area * wall_h
        expected_vol_nominal = base_vol + wall_vol_nominal
    
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol_nominal) / expected_vol_nominal
        assert rel_err < 0.03, (
            f"Volume: expected ~{expected_vol_nominal:.2f} (nominal), got {actual_vol:.2f}, rel_err={rel_err:.4f}"
        )
    
        # Openness check: point inside cavity should be outside solid
        cavity_pt = (0.0, 0.0, base_t + wall_h * 0.5)
        assert not solid.isInside(cavity_pt, tolerance=1e-6), (
            f"Open cavity: expected point {cavity_pt} to be outside solid (void), but it is inside"
        )
        # Point within wall should be inside solid
        wall_pt = (base_w / 2.0 - wall_t / 2.0, 0.0, base_t + wall_h * 0.5)
        assert solid.isInside(wall_pt, tolerance=1e-6), (
            f"Wall material: expected point {wall_pt} to be inside solid, but it is outside"
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00998749/gpt_generated.stl')
