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
        # Create larger rectangular base
        base = (
            cq.Workplane("XY")
            .rect(80, 50)  # 80mm x 50mm rectangle
            .extrude(15)   # Extrude 15mm tall
        )
    
        # Create cleaner L-shaped block using line drawings
        result = (
            base
            .faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .moveTo(-30, 15)  # Start at corner
            .hLine(20)    # Horizontal leg (20mm)
            .vLine(30)    # Vertical leg (30mm)
            .hLine(-40)   # Back to start
            .close()      # Close the shape
            .extrude(25)  # Extrude L-shape 25mm tall
            .faces(">Z")  # Select top face of L-shape
            .edges()      # Select all edges of top face
            .fillet(3)    # Add 3mm fillets to top edges only
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00998012/gpt_generated.stl')
