from test_ranking import compute_relevance

p1 = compute_relevance("hed", "Holistically-Nested Edge Detection", "We develop a new edge detection algorithm...", ["Computer vision"], 4085)
p2 = compute_relevance("hed", "Dose translation from animal to human studies revisited", "We calculate human equivalent dose (HED) in animal models...", ["Pharmacology"], 7132)
p3 = compute_relevance("hed", "HED Meteorites and Their Relationship to the Geology of Vesta", "The HED achondrite meteorites originate from...", ["Planetary science"], 254)

print(f"HED -> Holistically-Nested Edge Detection: {p1:.3f}")
print(f"HED -> Dose translation (Human Equivalent Dose): {p2:.3f}")
print(f"HED -> HED Meteorites: {p3:.3f}")

p_bf1 = compute_relevance("bone fracture detection system", "IBFDS: Intelligent bone fracture detection system", "An intelligent bone fracture detection system...", ["Computer vision"], 98)
p_bf2 = compute_relevance("bone fracture detection system", "Bone Fracture Detection System using CNN Algorithm", "Automatic bone fracture detection system using deep learning...", ["CNN"], 33)
p_prisma = compute_relevance("bone fracture detection system", "The PRISMA Statement for Reporting Systematic Reviews", "Systematic reviews evaluate health care interventions...", ["Medicine"], 31196)

print(f"\nBone Fracture -> IBFDS: {p_bf1:.3f}")
print(f"Bone Fracture -> Bone Fracture Detection System CNN: {p_bf2:.3f}")
print(f"Bone Fracture -> PRISMA Statement (31k cites): {p_prisma:.3f}")
