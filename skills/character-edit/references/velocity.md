# Velocity profiles (proven in a past edit)
u normalized 0..1, q source progress, source=start+(end-start)*q
- decel: q=.26*u+.74*(1-(1-u)**3.4)
- accel: q=.24*u+.76*u**3.7
- fast-slow-fast: q=.23*u+.385*(1-(1-u)**4.4+u**4.4)
- smoothstep: q=.48*u+.52*(u*u*(3-2*u))
- hold/constant: q=u
Use: closeups fast-slow-fast, helmet/takeoff accel, reactor decel, hero hold. Future: per-shot bezier speed keyframes integrated, preserve action peak on accent.
