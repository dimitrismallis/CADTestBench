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
        circumradius = 10.0   # circumradius of hexagon (center to vertex)
        height       = 5.0    # extrusion height
        n_sides      = 6
    
        # Derived geometry
        diameter = 2 * circumradius
        side_len = circumradius                        # for regular hexagon, side = circumradius
        apothem  = circumradius * math.sqrt(3) / 2    # inradius
        hex_area = (3 * math.sqrt(3) / 2) * circumradius**2
        expected_volume = hex_area * height
    
        print(f"[Params] circumradius={circumradius}, diameter={diameter}, height={height}")
        print(f"[Params] side_len={side_len:.4f}, apothem={apothem:.4f}")
        print(f"[Params] hex_area={hex_area:.4f}, expected_volume={expected_volume:.4f}")
    
        # --- Step 1: Create hexagonal 2D profile on XY plane ---
        wp = cq.Workplane("XY").polygon(n_sides, diameter)
    
        # --- Debug: Step 1 ---
        wire_count = wp.size()
        print(f"\n[Step 1 - Hex profile] Pending wires on stack: {wire_count}")
        print(f"[Step 1 - Hex profile] Expected: 1 wire on stack")
        print(f"[Step 1 - Hex profile] {'PASS' if wire_count == 1 else 'MISMATCH: expected 1 wire'}")
    
        # --- Step 2: Extrude the hexagon to create a 3D prism ---
        result = wp.extrude(height)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count  = result.faces().size()
        edge_count  = result.edges().size()
        vertex_count = result.vertices().size()
    
        print(f"\n[Step 2 - Extrude] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Extrude] Expected BBox: x≈{diameter:.4f}, y≈{2*apothem:.4f}, z={height:.4f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.4f}, Expected: {expected_volume:.4f}")
        print(f"[Step 2 - Extrude] Volume match: {'PASS' if abs(vol - expected_volume) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected: 8 = 2 hex + 6 rect sides)")
        print(f"[Step 2 - Extrude] Edge count: {edge_count} (expected: 18 = 6 top + 6 bottom + 6 vertical)")
        print(f"[Step 2 - Extrude] Vertex count: {vertex_count} (expected: 12 = 6 top + 6 bottom)")
        print(f"[Step 2 - Extrude] Face count: {'PASS' if face_count == 8 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Edge count: {'PASS' if edge_count == 18 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Vertex count: {'PASS' if vertex_count == 12 else 'MISMATCH'}")
    
        # --- Debug: Step 2 - Bounding box checks ---
        expected_xlen = diameter
        expected_ylen = 2 * apothem
        expected_zlen = height
    
        print(f"\n[Step 2 - BBox detail]")
        print(f"  X: got {bb.xlen:.4f}, expected {expected_xlen:.4f} -> {'PASS' if abs(bb.xlen - expected_xlen) < 0.01 else 'MISMATCH'}")
        print(f"  Y: got {bb.ylen:.4f}, expected {expected_ylen:.4f} -> {'PASS' if abs(bb.ylen - expected_ylen) < 0.01 else 'MISMATCH'}")
        print(f"  Z: got {bb.zlen:.4f}, expected {expected_zlen:.4f} -> {'PASS' if abs(bb.zlen - expected_zlen) < 0.01 else 'MISMATCH'}")
    
        # --- Debug: Step 2 - Face type checks ---
        planar_faces = result.faces("%Plane").size()
        print(f"\n[Step 2 - Face types] Planar faces: {planar_faces} (expected: 8)")
        print(f"[Step 2 - Face types] {'PASS' if planar_faces == 8 else 'MISMATCH'}")
    
        # --- Debug: Step 2 - Top and bottom faces ---
        top_faces    = result.faces(">Z").size()
        bottom_faces = result.faces("<Z").size()
        # Side faces = total - top - bottom
        side_face_count = face_count - top_faces - bottom_faces
        print(f"\n[Step 2 - Face positions] Top faces (>Z): {top_faces} (expected: 1)")
        print(f"[Step 2 - Face positions] Bottom faces (<Z): {bottom_faces} (expected: 1)")
        print(f"[Step 2 - Face positions] Side faces (total - top - bottom): {side_face_count} (expected: 6)")
        print(f"[Step 2 - Face positions] {'PASS' if top_faces==1 and bottom_faces==1 and side_face_count==6 else 'MISMATCH'}")
    
        # --- Debug: Step 2 - Investigate |Z selector behavior ---
        parallel_z = result.faces("|Z").size()
        print(f"\n[Step 2 - Selector debug] faces('|Z') count: {parallel_z}")
        print(f"  Note: |Z selects faces whose normal is perpendicular to Z.")
        print(f"  For a hex prism, only 2 side faces have normals exactly in ±X direction.")
        print(f"  The other 4 side faces have normals at 30°/60° angles — still perpendicular to Z.")
        print(f"  If |Z returns {parallel_z}, the selector may be more restrictive than expected.")
    
        # --- Debug: Step 2 - Normals of all faces ---
        print(f"\n[Step 2 - Face normals]")
        for i, face in enumerate(result.faces().vals()):
            n = face.normalAt()
            print(f"  Face {i}: normal=({n.x:.4f}, {n.y:.4f}, {n.z:.4f})")
    
        # --- Debug: Step 2 - Center of mass ---
        com = cq.Shape.centerOfMass(result.val())
        print(f"\n[Step 2 - Center of mass] CoM: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
        print(f"[Step 2 - Center of mass] Expected: (0, 0, {height/2:.4f})")
        print(f"[Step 2 - Center of mass] {'PASS' if abs(com.x) < 0.01 and abs(com.y) < 0.01 and abs(com.z - height/2) < 0.01 else 'MISMATCH'}")
    
        # --- Debug: Step 2 - isInside checks ---
        center_inside  = result.val().isInside((0, 0, height/2))
        outside_point  = result.val().isInside((circumradius + 1, 0, height/2))
        print(f"\n[Step 2 - isInside] Center (0,0,{height/2}): {center_inside} (expected: True)")
        print(f"[Step 2 - isInside] Outside ({circumradius+1},0,{height/2}): {outside_point} (expected: False)")
        print(f"[Step 2 - isInside] {'PASS' if center_inside and not outside_point else 'MISMATCH'}")
    
        # =========================================================================
        # --- Final object verification ---
        # =========================================================================
        TOL = 0.01
    
        # 1. Bounding box
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - diameter) < TOL, \
            f"BBox X: expected {diameter:.4f}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - 2*apothem) < TOL, \
            f"BBox Y: expected {2*apothem:.4f}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - height) < TOL, \
            f"BBox Z: expected {height:.4f}, got {bb.zlen:.4f}"
    
        # 2. Volume
        vol = result.val().Volume()
        assert abs(vol - expected_volume) / expected_volume < 0.001, \
            f"Volume: expected {expected_volume:.4f}, got {vol:.4f}"
    
        # 3. Total face count: 2 hex caps + 6 rectangular sides = 8
        total_faces = result.faces().size()
        assert total_faces == 8, \
            f"Total faces: expected 8, got {total_faces}"
    
        # 4. All faces are planar (no curved surfaces on a hex prism)
        assert result.faces("%Plane").size() == 8, \
            f"Planar faces: expected 8, got {result.faces('%Plane').size()}"
    
        # 5. Top and bottom cap faces
        assert result.faces(">Z").size() == 1, \
            f"Top faces: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, \
            f"Bottom faces: expected 1, got {result.faces('<Z').size()}"
    
        # 6. Side face count = total - top - bottom = 6
        side_faces = total_faces - result.faces(">Z").size() - result.faces("<Z").size()
        assert side_faces == 6, \
            f"Side faces: expected 6, got {side_faces}"
    
        # 7. Edge counts: 6 top + 6 bottom + 6 vertical = 18
        assert result.edges().size() == 18, \
            f"Total edges: expected 18, got {result.edges().size()}"
    
        # 8. Vertex counts: 6 top + 6 bottom = 12
        assert result.vertices().size() == 12, \
            f"Total vertices: expected 12, got {result.vertices().size()}"
    
        # 9. Center of mass at geometric center
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"CoM X: expected 0, got {com.x:.4f}"
        assert abs(com.y) < TOL, f"CoM Y: expected 0, got {com.y:.4f}"
        assert abs(com.z - height/2) < TOL, \
            f"CoM Z: expected {height/2:.4f}, got {com.z:.4f}"
    
        # 10. Point containment
        assert result.val().isInside((0, 0, height/2)), \
            "Center point should be inside the hexagonal prism"
        assert not result.val().isInside((circumradius + 1, 0, height/2)), \
            "Point outside circumradius should not be inside the prism"
    
        # 11. No cylindrical faces (pure hexagonal prism)
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # 12. Top face at correct Z position
        top_bb = result.faces(">Z").val().BoundingBox()
        assert abs(top_bb.zmax - height) < TOL, \
            f"Top face Z: expected {height:.4f}, got {top_bb.zmax:.4f}"
    
        # 13. Bottom face at Z=0
        bot_bb = result.faces("<Z").val().BoundingBox()
        assert abs(bot_bb.zmin - 0.0) < TOL, \
            f"Bottom face Z: expected 0.0, got {bot_bb.zmin:.4f}"
    
        print("\n[Final verification] All assertions PASSED ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00009823/gpt_generated.stl')
