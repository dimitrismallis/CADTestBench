import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given; treated as mm in CadQuery) ---
        L = 0.75       # overall length (X)
        W = 0.448905   # overall width (Y)
        depth = 0.136861  # extrusion depth (Z)
    
        hole_L = 0.328467  # hole overall length along X
        hole_W = 0.229927  # hole overall width along Y
        gap_req = 0.104015 # requested gap between holes along X
    
        # Small clearance to avoid tangency/coincident edges that can break OCCT boolean ops
        clearance = 1e-4
    
        # The given dimensions don't fit: 2*hole_L + gap_req > L.
        # Use the maximum gap that fits *with clearance* so holes remain strictly inside.
        gap_fit_nominal = max(0.0, L - 2.0 * hole_L)
        gap_fit = max(0.0, gap_fit_nominal - 2.0 * clearance)
    
        # Hole center-to-center spacing along X based on realized gap
        hole_pitch = hole_L + gap_fit
        x_centers = [-hole_pitch / 2.0, hole_pitch / 2.0]
    
        # Capsule using slot2D: overall length = slot_len + hole_W
        slot_len = max(0.0, hole_L - hole_W)
    
        # --- Step 1: Base block as an extruded rectangle ---
        result = cq.Workplane("XY").rect(L, W).extrude(depth)
    
        # --- Step 2: Cut two symmetric rounded-rectangle (capsule) holes through all ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(x, 0.0) for x in x_centers])
            .slot2D(slot_len, hole_W, angle=0)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - depth) < TOL, f"Overall Z depth: expected {depth}, got {bb.zlen}"
    
        # Centering and z extents
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"X centering: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Y centering: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - depth) < TOL, f"Z max: expected {depth}, got {bb.zmax}"
    
        # Ensure holes fit strictly inside in X and Y
        half_block_len = L / 2.0
        half_block_wid = W / 2.0
        half_hole_len = hole_L / 2.0
        half_hole_wid = hole_W / 2.0
    
        max_hole_x_extent = max(abs(x) for x in x_centers) + half_hole_len
        assert max_hole_x_extent <= half_block_len - clearance/2, (
            f"Hole X extent: expected <= {half_block_len - clearance/2}, got {max_hole_x_extent}"
        )
        assert half_hole_wid <= half_block_wid - clearance/2, (
            f"Hole Y half width: expected <= {half_block_wid - clearance/2}, got {half_hole_wid}"
        )
    
        # Top/bottom planar faces exist
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # Capsule ends => 2 cylindrical faces per hole => 4 total
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 4, f"Cylindrical faces: expected 4 (2 per hole end), got {cyl_faces}"
    
        # Hole through-ness and placement: line through each hole should hit 4 faces
        for i, xc in enumerate(x_centers):
            faces_hit = solid.facesIntersectedByLine((xc, 0.0, depth / 2.0), (0, 0, 1))
            assert len(faces_hit) == 4, (
                f"Hole {i} line intersection face count: expected 4 (top,bottom,2 cyl), got {len(faces_hit)}"
            )
    
        # Web between holes exists
        assert solid.isInside((0.0, 0.0, depth / 2.0), tolerance=1e-6), "Web between holes: expected solid at x=0,y=0"
    
        # Volume check (base minus 2 capsule holes)
        base_vol = L * W * depth
        hole_area = (hole_W * slot_len) + (math.pi * (hole_W / 2.0) ** 2)
        expected_vol = base_vol - 2.0 * hole_area * depth
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected ~{expected_vol}, got {actual_vol}"
        )
    
        # Gap sanity: realized gap should be close in spirit to requested (but cannot exceed fit)
        assert gap_fit <= gap_req + 1e-9, f"Gap: expected gap_fit<=gap_req, got gap_fit={gap_fit}, gap_req={gap_req}"
        assert abs(gap_fit - gap_req) / gap_req < 0.25, (
            f"Gap approximation: expected within 25% of requested {gap_req}, got {gap_fit}"
        )
    
        # Symmetry via COM
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected ~0, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00997878/gpt_generated.stl')
