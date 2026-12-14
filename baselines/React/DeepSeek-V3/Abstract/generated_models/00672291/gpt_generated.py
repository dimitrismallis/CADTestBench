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
        # Create L-shaped profile with fillets and holes
        l_bracket = (
            cq.Workplane("XY")
            # Start at origin, draw vertical leg (60mm tall, 12mm wide)
            .moveTo(0, 0)
            .hLine(12)  # 12mm width
            .vLine(60)  # 60mm height
            # Draw horizontal leg (40mm long, same 12mm width)
            .hLine(40)  # 40mm length
            .vLine(-12)  # back down to complete the L
            .hLine(-40)  # back to vertical leg
            .close()  # complete the wire
            # Extrude to 8mm thickness
            .extrude(8)
            # Add fillet to inside corner
            .edges("|Z and <X and <Y").fillet(5)
            # Add mounting holes
            .faces(">Z").workplane()
            .pushPoints([(6, 15), (6, 45)])  # Vertical leg holes
            .hole(5)
            .faces(">Z").workplane()
            .pushPoints([(20, 6), (35, 6)])  # Horizontal leg holes
            .hole(5)
        )
        return l_bracket
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00672291/gpt_generated.stl')
