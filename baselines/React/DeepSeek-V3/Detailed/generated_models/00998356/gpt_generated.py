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
        # Parameters
        base_length = 1.19143
        height = 0.85714
        corner_radius_inner = 0.094286
        corner_radius_outer = 0.214604 / 2
        hole_diameter = 0.094286
        extrude_height = 0.085714
        top_cut_height = height  # Same as full height to cut the tip
    
        # Create base triangle and extrude
        result = (
            cq.Workplane("XY")
            .moveTo(-base_length/2, 0)
            .lineTo(base_length/2, 0)
            .lineTo(0, height)
            .close()
            .extrude(extrude_height)
        )
    
        # Select bottom edges by finding edges with minimum Y coordinates
        bottom_edges = result.edges("|Z").vals()
        min_y = min([edge.Center().y for edge in bottom_edges])
        bottom_edges = [edge for edge in bottom_edges if abs(edge.Center().y - min_y) < 0.001]
    
        # Round bottom corners
        for edge in bottom_edges:
            result = result.edges(cq.NearestToPointSelector(edge.Center().toTuple())).fillet(corner_radius_inner)
    
        # Select left and right bottom edges for outer fillets
        left_edge = [e for e in bottom_edges if e.Center().x < 0][0]
        right_edge = [e for e in bottom_edges if e.Center().x > 0][0]
    
        result = result.edges(cq.NearestToPointSelector(left_edge.Center().toTuple())).fillet(corner_radius_outer)
        result = result.edges(cq.NearestToPointSelector(right_edge.Center().toTuple())).fillet(corner_radius_outer)
    
        # Cut top to make flat edge
        result = (
            result
            .faces(">Z")
            .workplane()
            .moveTo(0, height)
            .hLineTo(0.1)  # Small flat edge
            .close()
            .cutThruAll()
        )
    
        # Add corner holes
        result = (
            result
            .faces(">Z")
            .workplane()
            .pushPoints([(-base_length/2 + corner_radius_outer, corner_radius_outer),
                         (base_length/2 - corner_radius_outer, corner_radius_outer),
                         (0, height - corner_radius_outer)])
            .hole(hole_diameter)
        )
    
        # Add rectangular cutout at top
        result = (
            result
            .faces(">Z")
            .workplane()
            .moveTo(0, height - 0.2)
            .rect(0.3, 0.1)
            .cutThruAll()
        )
    
        # Add central hole at base
        result = (
            result
            .faces("<Z")
            .workplane()
            .hole(hole_diameter)
        )
    
        # Rotate and position
        result = result.rotate((0,0,0), (1,0,0), 90)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00998356/gpt_generated.stl')
