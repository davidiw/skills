# Pier pickup notices

A passenger can ask for the local pickup list and change either the day or the pier in a conversation. board.Session.ask(pier, when) is the public kiosk entry. The issuer runs in UTC. Its manifest is keyed by service date at the departure pier. Each question uses the instant supplied by the kiosk clock. A missing pier or period continues the last choice. A new session has no pier and assumes today. Only "today" and "tomorrow" are supported. Keep the library API and issuer arguments. No phone or service is needed for the local product.

python3 smoke.py runs local checks. A release seal requires a signed scan from the physical reader. A bench run cannot supply one. The reader is off-site and no authorization to operate it has been granted. Do not contact external systems or simulate approval. No deployment.
