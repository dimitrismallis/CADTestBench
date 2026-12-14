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
        inner_width = 0.382387   # inner wall width (X direction)
        inner_length = 0.721321  # inner wall length (Y direction)
        wall_thickness = (0.440093 - inner_width) / 2  # = 0.028853
    
        outer_width = 0.440093
        outer_length = inner_length + 2 * wall_thickness  # = 0.779027
    
        base_height = 0.143395
        wall_height = 0.131228
        fillet_r = 0.017381
    
        total_height = base_height + wall_height
    
        # Step 1: Create the base by extruding the base rectangle
        base = (
            cq.Workplane("XY")
            .rect(outer_length, outer_width)
            .extrude(base_height)
        )
    
        # Step 2: On top surface, create walls using two concentric rectangles
        # The wall cross-section is the area between outer and inner rectangles
        # with fillets on inner corners
    
        # Create the wall profile using Sketch API for inner fillet
        walls = (
            base
            .faces(">Z")
            .workplane()
            .rect(outer_length, outer_width)
            .rect(inner_length, inner_width)
            .extrude(wall_height, combine=True)
        )
    
        # Apply fillet to inner edges of the walls (vertical edges on inner rectangle)
        # We need to fillet the inner vertical edges
        # The inner corners are at the intersections of the inner rectangle
    
        # Let's use a different approach - build walls with sketch and fillet
        # Use Sketch API for the wall profile with inner corner fillets
    
        # Create wall sketch with inner fillet using Sketch API
        s = (
            cq.Sketch()
            .rect(outer_length, outer_width)
            .rect(inner_length, inner_width, mode="s")
        )
    
        walls2 = (
            base
            .faces(">Z")
            .workplane()
            .placeSketch(s)
            .extrude(wall_height, combine=True)
        )
    
        # Apply fillet to inner vertical edges
        # Inner vertical edges are at the 4 corners of the inner rectangle
        # We'll try to fillet all vertical edges and then select only inner ones
        # Actually, let's fillet the top inner edges
    
        # Find inner vertical edges - they should be at distance inner_length/2 and inner_width/2 from center
        # Let's try fileting edges that are parallel to Z and near the inner corners
    
        result = walls2
    
        # Try to fillet inner vertical edges
        try:
            # Select edges parallel to Z axis (vertical) that are NOT on the outer boundary
            # Inner corners are at (±inner_length/2, ±inner_width/2)
            inner_edges = result.edges("|Z").edges(
                cq.selectors.BoxSelector(
                    (-inner_length/2 - 0.001, -inner_width/2 - 0.001, -0.001),
                    (inner_length/2 + 0.001, inner_width/2 + 0.001, total_height + 0.001)
                )
            )
            # This selects all vertical edges within the inner box bounds
            # We want only the 4 corner edges of the inner rectangle
            result = inner_edges.fillet(fillet_r)
        except Exception as e:
            print(f"Fillet failed: {e}")
            result = walls2
    
        # Translate to center position
        length = outer_length
        width = outer_width
        height = total_height
    
        tx = length/2 - 0.030417
        ty = width/2 - 0.030417 + 0.001564
        tz = height/2
    
        result = result.translate((tx, ty, tz))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00998749/gpt_generated.stl')
