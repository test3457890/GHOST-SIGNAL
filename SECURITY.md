# Security and use boundary

GHOST SIGNAL is an intentionally weak cryptography exercise for offline education. Never use its encoder to secure data. It must not be connected to aircraft, real avionics, radio equipment or operational networks.

The server binds 127.0.0.1, restricts Host and cross-origin submissions, allowlists downloads, caps submission length and uses restrictive browser headers. It is not a hardened public service; local users share a case and can inspect the source. No authentication, production rate limiting or persistent competition records are implemented. Use isolated instances for learners.

Report unintended vulnerabilities privately to the repository owner rather than posting active exploitation details. The deliberate XOR weakness is part of the exercise.
