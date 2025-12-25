# Critical Hit Tables
# Mapped by Damage Type -> Severity (A-E) -> Description

CRITICAL_TABLE = {
    "Slash": {
        "A": "A shallow cut across the arm. Bleeding 1/round.",
        "B": "A solid slash to the chest. Ribs rattle. Stunned 1 round.",
        "C": "Deep gash! Muscle severed. -20 to actions. Bleeding 3/round.",
        "D": "Limb-severing strike! Massive trauma. Target falls unconscious.",
        "E": "Decapitation or bisection. Instant Death."
    },
    "Crush": {
        "A": "Bruised shoulder.",
        "B": "Wind knocked out. Stunned 1 round.",
        "C": "Bone fracture! -25 to actions. Stunned 2 rounds.",
        "D": "Internal hemorrhaging. Collapse. Dying in 3 rounds.",
        "E": "Head crushed like a melon. Instant Death."
    },
    "Pierce": {
        "A": "Flesh wound.",
        "B": "Deep puncture. Bleeding 2/round.",
        "C": "Organ pierced! Stunned and Bleeding 5/round.",
        "D": "Throat puncture. Silent gargle. Dying instantly.",
        "E": "Heart skewered. Instant Death."
    }
}
