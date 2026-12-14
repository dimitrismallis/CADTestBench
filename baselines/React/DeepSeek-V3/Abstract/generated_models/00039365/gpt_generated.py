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
        # Create parallelogram base with better proportions
        result = (
            cq.Workplane("XY")
            # Create parallelogram with 30 degree angle
            .moveTo(-30, -15)
            .lineTo(30, -15)
            .lineTo(40, 15)  # Angled side (30 degree slope)
            .lineTo(-20, 15)
            .close()
            .extrude(10)  # Extrude to 10mm height
            .edges("|Z").fillet(2)  # Add fillets to vertical edges
        )
    
        # Create centered square hole through the parallelogram
        result = (
            result.faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .center(5, 0)  # Center the square properly accounting for the angle
            .rect(15, 15)  # Create square
            .cutThruAll()  # Cut through entire solid
            .edges("|Z").fillet(1)  # Add small fillets to hole edges
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00039365/gpt_generated.stl')
