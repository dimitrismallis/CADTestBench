import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Main brick dimensions
        brick_size = 1.0
        brick_height = 1.8
        wall_thickness = 0.15
    
        # Stud dimensions
        stud_diameter = 0.6
        stud_height = 0.3
        stud_chamfer = 0.1
    
        # Create main brick body with fillets
        brick = (
            cq.Workplane("XY")
            .rect(brick_size, brick_size)  # 1x1 base
            .extrude(brick_height)         # Extrude to nearly double height
            .edges("|Z").fillet(0.05)      # Add small fillets to vertical edges
            .faces(">Z")                   # Select top face
            .shell(wall_thickness)         # Hollow out the brick
        )
    
        # Add stud on top with chamfer
        result = (
            brick.faces(">Z").workplane()  # Workplane on top face
            .circle(stud_diameter/2)       # Create stud profile
            .extrude(stud_height)          # Extrude stud
            .faces(">Z").edges()           # Select top edge of stud
            .chamfer(stud_chamfer)         # Add chamfer to stud
        )
    
        # Add LEGO text (simplified as small indentations)
        text_height = 0.05
        result = (
            result.faces(">Z").workplane()
            .text("LEGO", 0.2, text_height, cut=True)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00520726/gpt_generated.stl')
