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
        bulb_r = 10.0
    
        stem_w = 4.0
        stem_h = 28.0  # ~7x width
    
        # Stem bottom is tangent to circle at y=+bulb_r (touching but no overlap)
        stem_bottom_y = bulb_r
        stem_center_y = stem_bottom_y + stem_h / 2.0
    
        hole_d = 2.0
        hole_offset_down_from_top = 4.0
        hole_y = (stem_bottom_y + stem_h) - hole_offset_down_from_top
    
        depth = 3.0  # small extrusion depth
    
        # --- Step 1: Bulb wafer ---
        bulb = cq.Workplane("XY").circle(bulb_r).extrude(depth)
    
        # --- Step 2: Stem wafer (tangent touch at y=bulb_r) ---
        stem = (
            cq.Workplane("XY")
            .center(0, stem_center_y)
            .rect(stem_w, stem_h)
            .extrude(depth)
        )
    
        # --- Step 3: Keep as two solids (point contact) ---
        result = bulb.union(stem)
    
        # --- Step 4: Through hole near top of stem ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, hole_y)
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        shape = result.val()
        bb = shape.BoundingBox()
    
        exp_x = max(2 * bulb_r, stem_w)
        exp_y = (bulb_r + stem_h) - (-bulb_r)
        exp_z = depth
    
        assert abs(bb.xlen - exp_x) < TOL, f"BB X len: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"BB Y len: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"BB Z len: expected {exp_z}, got {bb.zlen}"
    
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"BB center X: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs(bb.ymin - (-bulb_r)) < TOL, f"BB ymin: expected {-bulb_r}, got {bb.ymin}"
        assert abs(bb.ymax - (bulb_r + stem_h)) < TOL, f"BB ymax: expected {bulb_r + stem_h}, got {bb.ymax}"
    
        # Expect 2 solids (bulb + stem) because they only touch at a point
        solids_wp = result.solids()
        n_solids = solids_wp.size()
        assert n_solids == 2, f"Solids: expected 2 (bulb + stem touching), got {n_solids}"
    
        solids = solids_wp.vals()
        bbs = [s.BoundingBox() for s in solids]
        bulb_idx = int(np.argmin([abs(bb_i.ymin - (-bulb_r)) for bb_i in bbs]))
        stem_idx = 1 - bulb_idx
        bb_bulb = bbs[bulb_idx]
        bb_stem = bbs[stem_idx]
    
        assert abs(bb_bulb.ymax - bulb_r) < TOL, f"Bulb ymax: expected {bulb_r}, got {bb_bulb.ymax}"
        assert abs(bb_stem.ymin - bulb_r) < TOL, f"Stem ymin: expected {bulb_r}, got {bb_stem.ymin}"
    
        # Volume check (no overlap area, tangent contact)
        outer_area = math.pi * bulb_r**2 + stem_w * stem_h
        hole_vol = math.pi * (hole_d / 2.0) ** 2 * depth
        exp_vol = (outer_area * depth) - hole_vol
        actual_vol = shape.Volume()
        assert abs(actual_vol - exp_vol) / exp_vol < 0.03, f"Volume: expected ~{exp_vol:.3f}, got {actual_vol:.3f}"
    
        # Each solid has top+bottom => 4 planar caps total
        planar_z = result.faces("|Z").size()
        assert planar_z == 4, f"Planar Z faces: expected 4 (2 per solid), got {planar_z}"
    
        # Cylindrical faces: bulb outer side + hole wall => 2
        cyl_faces_wp = result.faces("%Cylinder")
        cyl_n = cyl_faces_wp.size()
        assert cyl_n == 2, f"Cylindrical faces: expected 2 (bulb side + hole wall), got {cyl_n}"
    
        # Distinguish hole wall by its small XY size (~hole_d)
        cyl_faces = cyl_faces_wp.vals()
        cyl_bbs = [f.BoundingBox() for f in cyl_faces]
        small_idxs = [
            i for i, fbb in enumerate(cyl_bbs)
            if abs(fbb.xlen - hole_d) < 0.2 and abs(fbb.ylen - hole_d) < 0.2
        ]
        assert len(small_idxs) == 1, (
            f"Hole cylindrical face identification: expected 1 small cylinder ~{hole_d}mm, got {len(small_idxs)}"
        )
    
        # Hole should be empty at its center
        assert not shape.isInside((0, hole_y, depth / 2.0), tolerance=1e-6), (
            f"Hole presence: expected point at (0,{hole_y},{depth/2}) to be outside shape"
        )
    
        # Material should exist at bulb center and stem center
        assert shape.isInside((0, 0, depth / 2.0), tolerance=1e-6), "Bulb center should be inside shape"
        assert shape.isInside((0, stem_center_y, depth / 2.0), tolerance=1e-6), "Stem center should be inside shape"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00998074/gpt_generated.stl')
